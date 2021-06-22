import json
import time
import math
import pandas as pd
import dash
import dash_table as dt
import dash_core_components as dcc
import dash_html_components as html
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

from dash.dependencies import Input, Output, State
from django_plotly_dash import DjangoDash
from django.db.models import F
import numpy as np

from companies.models import Company, Product, ProductParameters, SimulationParameters, ProductPlanningParameters
from inventory.models import SimulationResult, SimulationSummary
from inventory_simulation.apps.inventory.simulations.user_params import UserParams
from ..constants import XY_AXIS, STOCK_POLICY_OPTIONS, SAFETY_STOCK_OPTIONS
from ...inventory.simulation_service import simulation_service

app = DjangoDash("simulation_dashboard", 
                external_stylesheets=[dbc.themes.LUX])

default_company = 1
active_company = Company.objects.all()
default_company = Company.objects.first()
active_products = Product.objects.active(company_id=default_company.id).all()
default_product = Product.objects.active(company_id=default_company.id).first()


popover_parameters = [
    dbc.PopoverHeader("Parameters"),
    dbc.PopoverBody(children=[
        dbc.Form(className="settings-box", children=[
            
            #Planning Parameters
            dbc.Row(className= "settings-box_title" ,children=[
                html.P("Planning Parameters")
                ]),

            #Lead time
            dbc.FormGroup(row=True, children=[
                dbc.Label("Lead Time (days)", html_for="lead_time", width=9),
                dbc.Col(dcc.Input(
                        id='lead_time',
                        type='text'),width = 3)]),
            
            #Lead Time Standard Deviation
            dbc.FormGroup(row=True, children=[
                dbc.Label("Lead Time Standard Deviation (days)", html_for="lead_time_std", width=9),
                dbc.Col(dcc.Input(
                        id='lead_time_std',
                        type='text'),width = 3)]),

            #lot Size Multiple
            dbc.FormGroup(row=True, children=[
                dbc.Label("Lot Size Multiple", html_for="lot_size_multiple", width=9),
                dbc.Col(dcc.Input(
                        id='lot_size_multiple',
                        type='text'),width = 3)]),

            #Review period
            dbc.FormGroup(row=True, children=[
                dbc.Label("Review period (days)", html_for="review_period_days", width=9),
                dbc.Col(dcc.Input(
                        id='review_period_days',
                        type='text'),width = 3)]),

            #Fixed Stock
            dbc.FormGroup(row=True, children=[
                dbc.Label("Safety Stock (units)", html_for="fixed_stock", width=9),
                dbc.Col(dcc.Input(
                        id='fixed_stock',
                        type='text'),width = 3)]),


            #Volume
            dbc.FormGroup(row=True, children=[
                dbc.Label("Volume (m3)", html_for="volume", width=9),
                dbc.Col(dcc.Input(
                        id='volume',
                        type='text'),width = 3)]),

            
        ]),
        dbc.Form(className="settings-box", children=[
            
            #Financial Parameters
            dbc.Row(className= "settings-box_title" ,children=[
                html.P("Financial Parameters")
                ]),

            #Unit Cost
            dbc.FormGroup(row=True, children=[
                dbc.Label("Cost ($/unit)", html_for="unit_cost", width=9),
                dbc.Col(dcc.Input(
                        id='unit_cost',
                        type='text'),width = 3)]),

            #Selling Price
            dbc.FormGroup(row=True, children=[
                dbc.Label("Selling Price ($/unit)", html_for="selling_price", width=9),
                dbc.Col(dcc.Input(
                        id='selling_price',
                        type='text'),width = 3)]),
            
            #Gross Margin
            dbc.FormGroup(row=True, children=[
                dbc.Label("Gross Margin (%)", html_for="gross_margin", width=9),
                dbc.Col(html.P(
                        id='gross_margin'),width = 3)]),
        ]),
        dbc.Button("Update", id="submit-button")
    ]),
]

layout = dbc.Container(fluid = True, children = [
    dbc.Row([

        dbc.Col(width=3 ,children=[

            dbc.Form(className="settings-box", children=[

                #Simulation Settings
                dbc.Row(className= "settings-box_title" ,children=[
                    html.P("Simulation Settings")
                    ]),
                


                #Safety Stock
                dbc.Row(children=[
                    dbc.Label("Safety Stock", html_for="safety-stock", width=3),
                    dbc.Col(dcc.Dropdown(
                            id="safety-stock",
                            options= SAFETY_STOCK_OPTIONS,
                                value=SAFETY_STOCK_OPTIONS[0]["value"],
                                clearable=False), width=9)]),

                #Stock Policy
                dbc.Row(children=[
                    dbc.Label("Stock Policy", html_for="stock-policy", width=3),
                    dbc.Col(dcc.Dropdown(
                            id="stock-policy",
                            options= STOCK_POLICY_OPTIONS,
                                value=STOCK_POLICY_OPTIONS[0]["value"],
                                clearable=False), width=9)]),


                #FixedStock
                dbc.Row(children=[
                    dbc.Label("Fixed Stock", html_for="fixed-stock", width=3),
                    dbc.Col(dbc.RadioItems(
                        id="fixed-stock",
                        options=[
                            {"label": "Yes", "value": True},
                            {"label": "No", "value": False},],
                        value=False,
                        inline=True),width=9)]),


                #Number of Simulations
                dbc.Row(children=[
                    dbc.Label("#Simulations", html_for="n_simulations", width=3),
                    dbc.Col(dbc.Input(id="n_simulations",type="number", min=0, max=90, step=1, value=90), width=9)]),

            ]),

            dbc.Form(className="settings-box", children=[

                #Product Information
                dbc.Row(className= "settings-box_title" ,children=[
                    html.P("Product Information")
                    ]),

                #Company dropdown
                dbc.FormGroup(row=True, children=[
                    dbc.Label("Company", html_for="company_id", width=3),
                    dbc.Col(dcc.Dropdown(
                        id="company_id",
                        options= [{"label": company.name, "value": company.id}
                        for company in active_company],
                        value= default_company.id,
                        placeholder="Select Company",clearable=False), width = 9)]),

                #Product code
                dbc.FormGroup(row=True, children=[
                    dbc.Label("Product Code", html_for="product-codes", width=3),
                    dbc.Col(dcc.Dropdown(
                        id="product-codes",
                        options=[{"label": item, "value": item}
                            for item in [product.code
                            for product in active_products]],
                        value= default_product.code,
                        placeholder="Select Product Code",clearable=False), width = 9)]),

                #Description
                dbc.FormGroup(row=True, children=[
                    dbc.Label("Description", html_for="description", width=3),
                    dbc.Col(html.P(
                            id='description'),width = 9)]),


                #See Planning Parameters
                dbc.FormGroup(row=True, children=[
                    dbc.Label("Parameters", html_for="parameters", width=3),
                    dbc.Col([dbc.Button(
                        "See details", id="click-target", color="primary", className="mr-1"
                    ),
                    dbc.Popover(
                        popover_parameters,
                        id="product_parameters",
                        target="click-target",
                        trigger="click",
                        container = "wrapper",
                    )],width = 9)]),
            ]),

            dbc.Button("Simulate", id="submit-button"),
            dbc.Button("Simulate All", id="submit-all-button"),
            html.Div(id="flag1"),
            html.Div(id="flag2")
        ]),

        dbc.Col(width=9, children=[
            dbc.Container(fluid=True, children=[
                dbc.Row([
                    dbc.Col(width=6,children=[
                        dbc.Row("INVENTORY PROFILE"),
                        dbc.Row(form=True, children=[
                            #Y-axis Dropdown
                            dbc.Col(width=6, children=[
                            dbc.FormGroup(row=True, children=[
                                dbc.Label("Days of Supply", id="simulation_label", html_for="simulation_index", width=8),
                                dbc.Col(dcc.Dropdown(
                                        id="simulation_index",clearable=False), width = 4)]),
                            ]),
                            #X-axis Dropdown 
                            dbc.Col(width=6, children=[
                            dbc.FormGroup(row=True, children=[
                                dbc.Label("Warm-Up Period", html_for="warm_up", width=6),
                                dbc.Col(dcc.RadioItems(
                                        id="warm_up",
                                        options=[
                                        {"label": "Yes", "value": True},
                                        {"label": "No", "value": False},],
                                        value=False),width=6)]),
                            ]),]),
                        dcc.Graph(id="area")
                    ]),
                    dbc.Col(width=6,children=[
                        dbc.Row("TRADE-OFF CURVE"),
                        dbc.Row(form=True, children=[
                            #Y-axis Dropdown
                            dbc.Col(width=6, children=[
                            dbc.FormGroup(row=True, children=[
                                dbc.Label("Y-axis", html_for="y-axis", width=3),
                                dbc.Col(dcc.Dropdown(
                                        id="y-axis",
                                        options=[
                                            {"label": label, "value": value}
                                            for value, label in XY_AXIS.items()],
                                        value="stockout",clearable=False), width = 9)]),
                            ]),
                            #X-axis Dropdown 
                            dbc.Col(width=6, children=[
                            dbc.FormGroup(row=True, children=[
                                dbc.Label("X-axis", html_for="x-axis", width=3),
                                dbc.Col(dcc.Dropdown(
                                        id="x-axis",
                                        options=[
                                            {"label": label, "value": value}
                                            for value, label in XY_AXIS.items()],
                                        value="avg_inventory_usd",clearable=False),width=9)]),
                            ]),]),
                        dcc.Graph(id="scatter")]),
                ]),
                dbc.Row(children="SUMMARY TABLE"),
                dbc.Row(id="summary-table")
            ])
        ])
    ]),
    dbc.Modal(
        [
            dbc.ModalHeader("Individual Simulation"),
            dbc.ModalBody("Simulation has been completed successfully!"),
            dbc.ModalFooter(
                dbc.Button(
                    "Close", id="close_modal_simulation", className="ml-auto"
                )
            ),
        ],
        id="modal_individual_simulation",
        centered=True,
    ),
    dbc.Modal(
        [
            dbc.ModalHeader("No simulation"),
            dbc.ModalBody("No simulation has been done yet!. Please click simulate button."),
            dbc.ModalFooter(
                dbc.Button(
                    "Close", id="close_no_simulation", className="ml-auto"
                )
            ),
        ],
        id="modal_no_simulation",
        centered=True,
    ),
    ])


app.layout = layout

@app.callback(
    [Output("product-codes","options"),
    Output("product-codes","value")],
    [Input("company_id","value")]
)

def update_product_dropdown(company_id, *args, **kwargs):
    active_products = Product.objects.active(company_id=company_id).all()
    default_product = Product.objects.active(company_id=company_id).first()
    prod_dd_options =  [{"label": item, "value": item} for item in [
                            product.code for product in active_products ]]
    return (prod_dd_options, default_product.code)
    

@app.callback(
    [
        
        Output("lead_time", "value"),
        Output("lead_time_std", "value"),
        Output("lot_size_multiple", "value"),
        Output("review_period_days", "value"),
        Output("fixed_stock", "value"),
        Output("volume", "value"),
        Output("unit_cost", "value"),
        Output("selling_price", "value"),
        Output("gross_margin","children"),
        Output("description","children")
    ],
    [
        Input("product-codes", "value"),
        Input("company_id","value")
    ],
)

def select_product(product_code, company_id, *args, **kwargs):

    product_description = Product.objects.get(company_id=company_id, code=product_code).description
    product_params = ProductParameters.objects.get(company_id=company_id, code=product_code)
    gross_margin = str(round((product_params.selling_price/product_params.unit_cost -1)*100,2))+'%'
    return (
        product_params.leadtime,
        product_params.leadtime_std,
        product_params.lot_size_multiple,
        product_params.review_period_days,
        product_params.fixed_stock,
        product_params.volume,
        product_params.unit_cost,
        product_params.selling_price,
        gross_margin,
        product_description
    )

@app.callback(
    [Output("simulation_label","children"),
    Output("simulation_index","options"),
    Output("simulation_index","value")],
    Input("safety-stock", "value"),
    [State("product-codes", "value"),
    State("company_id","value")]
)
def update_filter(safety_stock,product,company_id,*args,**kwargs):

    current = ProductPlanningParameters.objects.get(company_id=company_id,product__code=product)

    if safety_stock =="service_level":
        sim_title = "Service Level(%)"
        current_label = current.current_service_level/100
    elif safety_stock == "days_of_supply":
        sim_title = "Days of Supply"
        current_label = current.current_days_of_supply

    parameters = SimulationParameters.objects.filter(company=company_id).values(
        'simulation_index',safety_stock)

    index = np.argmin(list(map(lambda x:abs(x[safety_stock]-current_label),list(parameters))))

    options = [None]*len(parameters)
    for i, param in enumerate(parameters):
        if i==index:
            default_value = param['simulation_index']
        options[i]= {
            'label': str(round(float(param[safety_stock])*100,2)) +'%' if safety_stock =="service_level" else param[safety_stock],
            'value': param['simulation_index']
        }

    return sim_title,options,default_value


@app.callback(
    Output("modal_individual_simulation", "is_open"),
    [Input("submit-button", "n_clicks"),Input("close_modal_simulation", "n_clicks")],
    state=[
        State("modal_individual_simulation", "is_open"),
        State("stock-policy", "value"),
        State("safety-stock", "value"),
        State("fixed-stock", "value"),
        State("product-codes", "value"),
        State("company_id","value"),
    ], prevent_initial_call=True,
)

def submit( submit, close, is_open, stock_policy, safety_stock, is_fixed_stock, product_code, company_id,
    session_state=None, *args, **kwargs):

    ctx = dash.callback_context
    button_clicked = ctx.triggered[0]['prop_id'].split('.')[0]

    if button_clicked == 'close_modal_simulation':
        return False

    if button_clicked == 'submit-button':
        user_params = UserParams(
            product_code= product_code,
            company_code= company_id,
            stock_policy = stock_policy,
            safety_stock= safety_stock, 
            is_fixed_stock= is_fixed_stock,
        )

        simulation_service(user_params)
        return True
    


@app.callback(
    [Output("flag2","children")],
    [Input("submit-all-button", "n_clicks"),],
    state=[
        State("stock-policy", "value"),
        State("safety-stock", "value"),
        State("fixed-stock", "value"),
        State("company_id","value"),
    ], prevent_initial_call=True,
)

def submit_all( _ , stock_policy, safety_stock, is_fixed_stock, company_id,
    session_state=None, *args, **kwargs):

    for company in Company.objects.all():
        #if (company.id != 8 and company.id != 9): continue
        print(f'Simulating:{company.description}')
        for product in Product.objects.filter(company=company):
            for safety_stock in ['service_level','days_of_supply']:
                print(f'{product.code} - {safety_stock}')
                user_params = UserParams(
                    product_code= product.code,
                    company_code= company.id,
                    stock_policy = stock_policy,
                    safety_stock= safety_stock, 
                    is_fixed_stock= is_fixed_stock,
                )
                simulation_output = simulation_service(user_params)

    return ["complete all!"]


@app.callback(
    Output("scatter","figure"),
    [Input("x-axis", "value"),
    Input("y-axis", "value"),
    Input("stock-policy", "value"),
    Input("safety-stock", "value"),
    Input("fixed-stock", "value"),
    Input("product-codes", "value"),
    Input("company_id","value")]
)
def update_trade_off(x_axis,y_axis,stock_policy,safety_stock,fixed_stock,product, company_id):
    
    product_id = Product.objects.get(company_id=company_id,code=product).id
    trade_off_data = pd.DataFrame(SimulationSummary.objects.filter(company_id=company_id, product=product_id,
    safety_stock=safety_stock,stock_policy=stock_policy).order_by(x_axis).values(x_axis,y_axis))

    if trade_off_data.empty:
        return {}

    data_x = [float(i) for i in trade_off_data[x_axis]]
    data_y = [float(i) for i in trade_off_data[y_axis]]

    smooth_y = get_smoothed_curve(data_x, data_y)
    smooth_y = [round(i, 4) for i in smooth_y]

    scatter = go.Figure()

    scatter.add_trace(
        go.Scatter(
            x= data_x,
            y= data_y,
            mode="lines+markers",
            name="Simulated",
            line_color="orange",
        )
    )

    scatter.add_trace(
        go.Scatter(
            x = data_x,
            y = smooth_y,
            mode ="lines",
            name ="Smoothed",
            line_color="blue",
        )
    )

    scatter.update_layout(
        xaxis_title= XY_AXIS[x_axis],
        yaxis_title= XY_AXIS[y_axis],
    )

    return scatter


@app.callback(
    Output("area","figure"),
    [Input("simulation_index", "value"),
    Input("warm_up", "value"),
    Input("stock-policy", "value"),
    Input("safety-stock", "value"),
    Input("fixed-stock", "value"),
    Input("product-codes", "value"),
    Input("company_id","value")]
)
def update_area(sim_index,warm_up,stock_policy,safety_stock,fixed_stock,product,company_id):
    
    product_id = Product.objects.get(company_id=company_id,code=product).id
    area_data = pd.DataFrame(SimulationResult.objects.filter(company_id=company_id, 
        product=product_id,safety_stock=safety_stock,stock_policy=stock_policy, 
        index= sim_index).order_by('date').values('date','demand','forecast','inventory','backorder','first_day','day')
    )

    if area_data.empty:
        return {}

    planning_parameters = ProductPlanningParameters.objects.get(product=product_id)

    #first_day = area_data["first_day"][0]
    first_day = area_data["first_day"][0]
    first_day_lt_wu = first_day  + 100

    if warm_up:
        index= first_day 
        first_date = area_data["date"][first_day]
        wup_date = area_data["date"][first_day_lt_wu]
    else:
        index = first_day_lt_wu 


    filled_area = go.Figure()
    filled_area.add_trace(
        go.Scatter(
            x=area_data["date"][first_day:],
            y=area_data["demand"][first_day:],
            fill="tozeroy",
            name="Demand",
            line_color="green",
            mode="none",
        )
    )
    filled_area.add_trace(
        go.Scatter(
            x=area_data["date"][first_day:],
            y=area_data["inventory"][first_day:],
            fill="tozeroy",
            name="Inventory",
            line_color="aqua",
            mode="none",
        )
    )
    filled_area.add_trace(
        go.Scatter(
            x=area_data["date"][first_day:],
            y=area_data["backorder"][first_day:],
            fill="tozeroy",
            name="Backorder",
            line_color="red",
            mode="none",
        )
    )

    filled_area.add_trace(
        go.Scatter(
            x=area_data["date"][first_day:],
            y=area_data["forecast"][first_day:],
            fill="tozeroy",
            name="Forecast",
            line_color="black",
            mode="none",
        )
    )

    filled_area.update_layout(
        yaxis_title="Units",
    )

    if warm_up:
        filled_area.add_vrect(x0=first_date, x1=wup_date, 
            annotation_text="Warm-up", annotation_position="top left",
            fillcolor="green", opacity=0.25, line_width=0)


    return filled_area


@app.callback(
    [Output("modal_no_simulation","is_open"), Output("summary-table","children")],
    [Input("close_no_simulation","n_clicks"),
    Input("stock-policy", "value"),
    Input("safety-stock", "value"),
    Input("fixed-stock", "value"),
    Input("product-codes", "value"),
    Input("company_id","value")]
)
def update_summary_table(n1, stock_policy,safety_stock,fixed_stock,product,company_id):

    ctx = dash.callback_context
    if ctx.triggered:
        button_clicked = ctx.triggered[0]['prop_id'].split('.')[0]
        if button_clicked == 'close_no_simulation':
            return False, {}

    product_id = Product.objects.get(company_id=company_id,code=product).id
    summary_data = pd.DataFrame(SimulationSummary.objects.filter(company_id=company_id, 
    product=product_id, safety_stock=safety_stock, stock_policy=stock_policy).order_by('simulation_index').values(
        'simulation_index','simulation_param', 'avg_back_orders', 'avg_inventory',
        'avg_inventory_usd','max_inventory_m3', 'stockout', 'fillrate'))

    if summary_data.empty:
        return True, {}
    
    if safety_stock =="service_level":
        sim_title = "Service Level (%)"
        summary_data['simulation_param'] = summary_data['simulation_param'].apply(lambda x: str(round(x*100,2)) + '%')
    elif safety_stock == "days_of_supply":
        sim_title = "Days of Supply"
    
    summary_data['avg_back_orders'] = summary_data['avg_back_orders'].apply(lambda x: human_format(x))
    summary_data['avg_inventory'] = summary_data['avg_inventory'].apply(lambda x: human_format(x))
    summary_data['avg_inventory_usd'] = summary_data['avg_inventory_usd'].apply(lambda x: human_format(x))
    summary_data['max_inventory_m3'] = summary_data['max_inventory_m3'].apply(lambda x: human_format(x))
    summary_data['stockout'] = summary_data['stockout'].apply(lambda x: str(round(x*100,2)) + '%')
    summary_data['fillrate'] = summary_data['fillrate'].apply(lambda x: str(round(x*100,2)) + '%')


    summary_data.rename(columns={
        'simulation_index': '# Simulation',
        'simulation_param': sim_title,
        'avg_back_orders': 'Avg. Backorders (Units)',
        'avg_inventory': 'Avg. Inventory (Units)',
        'avg_inventory_usd': 'Avg. Inventory (USD)',
        'max_inventory_m3': 'Max. Inventory (m3)',
        'stockout': 'Stockout Rate (%)',
        'fillrate': 'Fill Rate (%)',
    }, inplace=True)

    return False, dbc.Table.from_dataframe(summary_data,striped=True, bordered=True, hover=True)



def linear_least_squares_regression(x, y):
    sumxy, sumx, sumy, sumx2, n  = 0, 0, 0, 0, 0

    for i in range(0, y.__len__()):
        if y[i] != float("inf"):
            n += 1
            sumx += float(x[i])
            sumy += float(y[i])
            sumxy += float(x[i]) * float(y[i])
            sumx2 += float(x[i] ** 2)

    if (n * sumx2 - (sumx ** 2)) == 0:
        return [0, 0]
    a = (n * sumxy - sumx * sumy) / (n * sumx2 - (sumx ** 2))
    b = (sumx2 * sumy - sumx * sumxy) / (n * sumx2 - (sumx ** 2))

    return [a, b]

def get_smoothed_curve(x, y):

    log_x = [math.log(i+ np.finfo(float).eps) for i in x]
    log_y = [math.log(i+ np.finfo(float).eps) for i in y]

    nsim = len(y)

    [m, n] = linear_least_squares_regression(log_x, log_y)
    power_fit = []
    for i in range(0, nsim):
        a = math.exp(n)
        b = round(x[i]) ** m
        power_fit.append(a * b)

    power_AE = []
    for i in range(0, nsim):
        power_AE.append(abs(y[i] - power_fit[i]))

    [m2, n2] = linear_least_squares_regression(x, log_y)
    expo_fit = []
    for i in range(0, nsim):
        a = math.exp(n2)
        b = math.exp(round(x[i]) * m2)
        expo_fit.append(a * b)

    expo_AE = []
    for i in range(0, nsim):
        expo_AE.append(abs(y[i] - expo_fit[i]))

    cumulative_error_P = sum(power_AE)
    cumulative_error_E = sum(expo_AE)
    fit = power_fit if cumulative_error_P <= cumulative_error_E else expo_fit

    return fit

def human_format(n, decimals=2):
    millnames = ['', 'K', 'M', 'B', 'T', 'P', 'E', 'Z', 'Y']
    n = float(n)
    idx = max(0, min(len(millnames) - 1,
                        int(math.floor(0 if n == 0 else math.log10(abs(n)) / 3))))
    result = '{:.{decimals}f}'.format(n / 10**(3 * idx), decimals=decimals)
    return '{0}{dx}'.format(result, dx= millnames[idx])
