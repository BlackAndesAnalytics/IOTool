import json
import time
import pandas as pd
import dash_table as dt
import dash
import dash_core_components as dcc
import dash_html_components as html
import plotly.graph_objects as go
import numpy as np
import decimal
from dash import callback_context, no_update
from dash.dependencies import Input, Output, State
from django_plotly_dash import DjangoDash
import dash_bootstrap_components as dbc
from companies.models import Company, Product, ProductParameters, SimulationParameters, ProductPlanningParameters
from inventory.models import SimulationSummary,OptimizationResult,OptimizationCombination
from inventory_simulation.apps.inventory.simulations.user_params import UserParams
from ..constants import X_AXIS, Y_AXIS, STOCK_POLICY_OPTIONS, SAFETY_STOCK_OPTIONS
from ...inventory.optimization.genetic_algorithm import TradeOffCurve


app = DjangoDash("optimization_dashboard", 
                external_stylesheets=[dbc.themes.LUX])


active_company = Company.objects.all()
default_company = Company.objects.first()
active_products = Product.objects.active(company_id=default_company.id).all()
default_product = Product.objects.active(company_id=default_company.id).first()

app.title = "Inventory Optimization Dashboard"
app.layout = dbc.Container(fluid=True, children =[
    dcc.Store(id='current_point', storage_type='local'),
    dcc.Store(id='current_mix', storage_type='local'),
    dbc.Row([
        dbc.Col(width=3, children=[
            dbc.Form(className="settings-box", children=[

                #Simulation Settings
                dbc.Row(className= "settings-box_title" ,children=[
                    html.P("Simulation Settings")
                    ]),

                dbc.FormGroup(row=True, children=[
                    dbc.Label("Company", html_for="company_id", width=3),
                    dbc.Col(dcc.Dropdown(
                        id="company_id",
                        options= [{"label": company.name, "value": company.id}
                        for company in active_company],
                        value= default_company.id,
                        placeholder="Select Company",clearable=False), width = 9)]),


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
                    dbc.Label("Stock Policy", html_for="policy-stock", width=3),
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
                    dbc.Label("#Simulations", html_for="num_simulations", width=3),
                    dbc.Col(dbc.Input(type="number", min=0, max=120, step=1, value =90), width=9)]),           
            ]),
            dbc.Form(className="settings-box", children=[

                #Simulation Settings
                dbc.Row(className= "settings-box_title" ,children=[
                    html.P("Current Scenario Settings")
                    ]),

                dbc.FormGroup(row=True, children=[
                    dbc.Label("Company", html_for="current_company_id", width=3),
                    dbc.Col(dcc.Dropdown(
                        id="current_company_id",
                        options= [{"label": company.name, "value": company.id}
                        for company in active_company],
                        value= default_company.id,
                        placeholder="Select Company",clearable=False), width = 9)]),


                #Simulation Param
                dbc.Row(children=[
                    dbc.Label("Days of Supply", id="current_simulation_label", html_for="current_simulation_index", width=3),
                    dbc.Col(dcc.Dropdown(
                            id="current_simulation_index",
                                clearable=False), width=9)]),       
            ]),

            dbc.Button("Simulate", id="submit-button"),]),

        dbc.Col(width=9,children=[
            dbc.Spinner(
                id="loading-optimization",
                color="black",
                children= dbc.Container(fluid=True, children=[
                    dbc.Row([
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
                                                for value, label in Y_AXIS.items()],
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
                                                for value, label in X_AXIS.items()],
                                            value="us_dollar",clearable=False),width=9)]),
                                ]),]),
                            dcc.Graph(id="tradeoff")
                        ]),

                        dbc.Col(width=6,children=[
                            dbc.Container(fluid=True, className="cards_grid", children=[

                                dbc.Card(className="hidden_card"),
                                dbc.Card(dbc.CardBody(html.H5("Current Status",
                                className="card-title")) , color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.H5("Selected Scenario",
                                className="card-title")) , color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.H5("Gap",
                                className="card-title")) , color="dark", inverse=True),

                                dbc.Card(dbc.CardBody(html.H5("Inventory (USD)",
                                className="card-title")), color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.P(id="current_inventory",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="selected_inventory",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="gap_inventory",
                                className="card-body"))),

                                dbc.Card(dbc.CardBody(html.H5("Stockout Rate (%)",
                                className="card-title")) , color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.P(id="current_stockout",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="selected_stockout",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="gap_stockout",
                                className="card-body"))),

                                dbc.Card(dbc.CardBody(html.H5("Revenue (USD)",
                                className="card-title")) , color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.P(id="current_revenue",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="selected_revenue",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="gap_revenue",
                                className="card-body"))),

                                dbc.Card(dbc.CardBody(html.H5("Gross Margin (USD)",
                                className="card-title")) , color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.P(id="current_gross_margin",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="selected_gross_margin",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="gap_gross_margin",
                                className="card-body"))),

                            ])
                            ]),
                    ]),
                    dbc.Row(children="SUMMARY TABLE"),
                    dbc.Row(id="product-table")
            ])) 
        ])
    ]),
    dbc.Modal(
        [
            dbc.ModalHeader("Individual Optimization"),
            dbc.ModalBody("Optimization has been completed successfully!"),
            dbc.ModalFooter(
                dbc.Button(
                    "Close", id="close_modal_optimization", className="ml-auto"
                )
            ),
        ],
        id="optimization_completed",
        centered=True,
    ),
    

])

@app.callback(
    [Output("current_simulation_label","children"),
    Output("current_simulation_index","options"),
    Output("current_simulation_index","value")],
    Input("safety-stock", "value"),
    State("current_company_id","value")
)
def update_filter(safety_stock,company_id,*args,**kwargs):

    if safety_stock =="service_level":
        sim_title = "Service Level(%)"
        current_label = decimal.Decimal(0.95)
    elif safety_stock == "days_of_supply":
        sim_title = "Days of Supply"
        current_label = 15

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
    Output("current_mix","data"),
    [Input("current_company_id","value"),
    Input("current_simulation_index","value"),
    Input("safety-stock","value")])
def set_current_mix(company_id, simulation_index, safety_stock, *args, **kwargs):

    dict_mix = {}
    for prod in Product.objects.filter(company_id = company_id):
        dict_mix[prod.code] = simulation_index
    return dict_mix

@app.callback(
    Output("current_point","data"),
    [Input("y-axis","value"),
    Input("x-axis","value"),
    Input("current_mix","data")],
    [State("current_company_id","value"),
    State("safety-stock","value"),
    State("stock-policy","value")],
    prevent_initial_call = True
)
def set_current_point(y_axis, x_axis, current_mix, current_company, 
safety_stock, stock_policy, *args, **kwargs):

    fitness = {}
    x_value, y_value, temp = 0, 0, 0

    for code in current_mix: 
        product = Product.objects.get(company_id = current_company, code = code)
        
        sim_index = current_mix[code]
        item = pd.DataFrame(SimulationSummary.objects.filter(safety_stock= safety_stock,
                stock_policy=stock_policy, company= current_company, 
                product= product, simulation_index =sim_index).values('avg_inventory_usd','avg_inventory_m3',
                'stockout','fillrate','total_sales_usd'))

        if x_axis == 'volume':    
            x_value += item.avg_inventory_m3[0]
        elif x_axis == "us_dollar":
            x_value += item.avg_inventory_usd[0]
        
        if y_axis == 'stockout':
            y_value += item.stockout[0]

        elif y_axis == "fillrate":
            y_value += (1- item.fillrate[0]) * item.total_sales_usd[0]
            temp += item.total_sales_usd[0]


    if y_axis == 'stockout':
        y_value = y_value / len(current_mix)
    elif y_axis == "fillrate":
        y_value = y_value / temp

    fitness['x_value'] = x_value
    fitness['y_value'] = y_value

    return fitness

@app.callback(
    [Output("product-table", "children"),

    Output("current_inventory", "children"),
    Output("current_stockout", "children"),
    Output("current_revenue", "children"),
    Output("current_gross_margin", "children"),
    
    Output("selected_inventory", "children"),
    Output("selected_stockout", "children"),
    Output("selected_revenue", "children"),
    Output("selected_gross_margin", "children"),
    
    Output("gap_inventory", "children"),
    Output("gap_stockout", "children"),
    Output("gap_revenue", "children"),
    Output("gap_gross_margin", "children"),
    ],
    [Input("tradeoff", "hoverData"),
    Input("current_mix","data")
    ],
    state=[
        State("stock-policy", "value"),
        State("safety-stock", "value"),
        State("fixed-stock", "value"),
        State("y-axis", "value"),
        State("x-axis", "value"),
        State("company_id","value"),
        State("current_company_id","value"),
        State("current_point","data")
    ], prevent_initial_call=True)
def update_table(hoverData, current_mix, stock_policy, safety_stock, is_fixed_stock,
y_axis,x_axis, company, current_company, current, *args,**kwargs):
    
    if hoverData is None:
        return [no_update] * 13
    elif hoverData['points'][0].get('meta') is None:
        return [no_update] * 13
    
    id_optimization = hoverData['points'][0]['meta']
    selected= OptimizationResult.objects.get(id=id_optimization)
    company = selected.company
    current_company= Company.objects.get(id = current_company)
    products = Product.objects.filter(company=company)

    product_data = [None]* len(products)
    current_data = [None]* len(products)
    selected_data = [None]* len(products)
    gap_data = [None]* len(products)
    
    current_revenue, selected_revenue = 0, 0
    
    for i, prod in enumerate(products):

        selected_scenario = OptimizationCombination.objects.get(opt_result=selected, product=prod)
        current_sim_index = current_mix[prod.code]

        selected_sim = SimulationSummary.objects.get(company = company,
        product= prod, safety_stock= safety_stock, stock_policy= stock_policy,
        simulation_index = selected_scenario.sim_index)

        current_sim = SimulationSummary.objects.get(company = current_company,
        product__code= prod.code, safety_stock= safety_stock, stock_policy= stock_policy,
        simulation_index = current_sim_index)

        current_revenue += current_sim.total_shipments
        selected_revenue += selected_sim.total_shipments

        if safety_stock=='service_level':
            product_data[i] = get_TableRow_service_level(prod, selected_sim, current_sim) 
        elif safety_stock=='days_of_supply':
            product_data[i] = get_TableRow_days_of_supply(prod, selected_sim, current_sim) 

    current_inventory = round_thousands(decimal.Decimal(current['x_value']))
    current_stockout = format_percentage(decimal.Decimal(current['y_value']))
    current_revenue =  round_thousands(current_revenue)
    current_gross_margin = current_revenue - current_inventory

    selected_inventory = round_thousands(selected.x_value)
    selected_stockout = format_percentage(selected.y_value)
    selected_revenue =  round_thousands(selected_revenue)
    selected_gross_margin = selected_revenue - selected_inventory
    
    gap_inventory =  selected_inventory - current_inventory
    gap_stockout = format_percentage(selected.y_value - decimal.Decimal(current['y_value']))
    gap_revenue = selected_revenue - current_revenue
    gap_gross_margin = selected_gross_margin - current_gross_margin

    dbc_product =  dbc.Table.from_dataframe(pd.DataFrame(product_data),striped=True, bordered=True, hover=True)

    return dbc_product, current_inventory, current_stockout, current_revenue, current_gross_margin,\
    selected_inventory, selected_stockout, selected_revenue , selected_gross_margin,\
    gap_inventory, gap_stockout, gap_revenue, gap_gross_margin

def get_TableRow_service_level(prod, selected_sim, current_sim):
    return {
        'Code': str(prod.code), 
        'Description': str(prod.description),  

        'Service Level - Current': format_percentage(current_sim.simulation_param), 
        'Inventory (Units) - Current': round_thousands(current_sim.avg_inventory), 
        'Inventory (USD) - Current': round_thousands(current_sim.avg_inventory_usd), 
        'Stockout Rate - Current': format_percentage(current_sim.stockout),  

        'Service Level - Selected': format_percentage(selected_sim.simulation_param), 
        'Inventory (Units) - Selected': round_thousands(selected_sim.avg_inventory), 
        'Inventory (USD) - Selected': round_thousands(selected_sim.avg_inventory_usd), 
        'Stockout Rate - Selected': format_percentage(selected_sim.stockout),  

        'Service Level - Gap': format_percentage(selected_sim.simulation_param - current_sim.simulation_param), 
        'Inventory (Units) - Gap': round_thousands(selected_sim.avg_inventory - current_sim.avg_inventory), 
        'Inventory (USD) - Gap': round_thousands(selected_sim.avg_inventory_usd - current_sim.avg_inventory_usd), 
        'Stockout Rate - Gap': format_percentage(selected_sim.stockout - current_sim.stockout) 
    }

def get_TableRow_days_of_supply(prod, selected_sim, current_sim):
    return {
        'Code':str(prod.code), 
        'Description': str(prod.description),  

        'DOS - Current': int(current_sim.simulation_param), 
        'Inventory (Units) - Current': round_thousands(current_sim.avg_inventory), 
        'Inventory (USD) - Current': round_thousands(current_sim.avg_inventory_usd), 
        'Stockout Rate - Current': format_percentage(current_sim.stockout),  

        'DOS - Selected': int(selected_sim.simulation_param), 
        'Inventory (Units) - Selected': round_thousands(selected_sim.avg_inventory), 
        'Inventory (USD) - Selected': round_thousands(selected_sim.avg_inventory_usd), 
        'Stockout Rate - Selected': format_percentage(selected_sim.stockout),  

        'DOS - Gap': int(selected_sim.simulation_param - current_sim.simulation_param),
        'Inventory (Units) - Gap': round_thousands(selected_sim.avg_inventory - current_sim.avg_inventory), 
        'Inventory (USD) - Gap': round_thousands(selected_sim.avg_inventory_usd - current_sim.avg_inventory_usd), 
        'Stockout Rate - Gap': format_percentage(selected_sim.stockout - current_sim.stockout) 
    }

def format_percentage(number):
    return str(round(number * 100, 2)) + '%'

def round_thousands(number):
    return round(number / 1000, 2)

def get_delta(before, after):
    return (float(after) - float(before)) / float(before) * 100

@app.callback(
    Output("tradeoff", "figure"),
    [Input("y-axis", "value"),
    Input("x-axis", "value"),
    Input("current_point","data")],
    state=[State("company_id","value")],
)
def show_graph(y_axis, x_axis, current, company_id, *args, **kwargs):

    x_axis_title = {'us_dollar':'Avg. Inventory (USD)',
        'volume':'Max Inventory (m3)'}
    
    y_axis_title = {'stockout': 'Stockout Rate (%)',
        'fillrate':'Fill Rate (%)'}


    scatter = go.Figure()

    scatter.add_trace(
            go.Scatter(
                x = [current['x_value']],
                y = [current['y_value']],
                meta = None,
                mode='markers',
                name="Current Scenario",
            ))
        
    for c in Company.objects.all():
        company = Company.objects.get(id=c.id)
        data = OptimizationResult.objects.filter(company=company,
        x_axis = x_axis, y_axis = y_axis, current=False).values('id','x_value','y_value','current')
        
        data = pd.DataFrame(data).sort_values('x_value')

        if not data.empty:
            scatter.add_trace(
                go.Scatter(
                    x = data['x_value'].values.tolist(),
                    y= data['y_value'].values.tolist(),
                    meta = data['id'],
                    mode='lines+markers',
                    name=c.name,
                )
            )

    scatter.update_layout(
        xaxis_title= x_axis_title[x_axis],
        yaxis_title= y_axis_title[y_axis],
    )

    return scatter


@app.callback(
    Output("optimization_completed", "is_open"),
    [Input("submit-button", "n_clicks"), Input("close_modal_optimization","n_clicks")],
    state=[
        State("stock-policy", "value"),
        State("safety-stock", "value"),
        State("fixed-stock", "value"),
        State("y-axis", "value"),
        State("x-axis", "value"),
        State("company_id","value"),
        State("optimization_completed", "is_open"),
    ],prevent_initial_call=True,
)
def submit(n1, n2, stock_policy, safety_stock, is_fixed_stock, y_axis, 
x_axis ,company_id, is_open, session_state=None, *args, **kwargs):
    
    ctx = dash.callback_context
    button_clicked = ctx.triggered[0]['prop_id'].split('.')[0]

    if button_clicked == 'close_modal_optimization':
        return False

    if button_clicked == 'submit-button':

        for company in Company.objects.all():
            if (company.id != 8 and company.id != 9): continue
            print(f'Optimizing:{company.description}')
            for safety_stock in ['service_level','days_of_supply']:
                for x_axis in ['us_dollar','volume']:
                    for y_axis in ['stockout','fillrate']:
                        print(f'{safety_stock},{x_axis},{y_axis}')
                        optimization_params = {
                            'company_id' : company.id,
                            'safety_stock': safety_stock,
                            'stock_policy': stock_policy,
                            'x_axis': x_axis,
                            'y_axis': y_axis,
                            'is_fixed_stock': is_fixed_stock,
                        }
                        TradeOffCurve(optimization_params).process()

        return True
