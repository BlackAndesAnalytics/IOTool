import json
import time
import pandas as pd
import dash_table as dt
import dash
import math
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
from ..constants import X_AXIS, Y_AXIS, XY_AXIS, STOCK_POLICY_OPTIONS, SAFETY_STOCK_OPTIONS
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
            dbc.Container(fluid=True, children=[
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
                                            value="avg_inventory_usd",clearable=False),width=9)]),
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

                                dbc.Card(dbc.CardBody(html.H5("Avg. Inventory (USD)",
                                className="card-title")), color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.P(id="current_inventory",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="selected_inventory",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="gap_inventory",
                                className="card-body"))),

                                dbc.Card(dbc.CardBody(html.H5("Stockout Rate (%)",
                                className="card-title", id="kpi-title")) , color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.P(id="current_stockout",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="selected_stockout",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="gap_stockout",
                                className="card-body"))),

                                dbc.Card(dbc.CardBody(html.H5("On-Time Shipments (USD)",
                                className="card-title")) , color="dark", inverse=True),
                                dbc.Card(dbc.CardBody(html.P(id="current_revenue",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="selected_revenue",
                                className="card-body"))),
                                dbc.Card(dbc.CardBody(html.P(id="gap_revenue",
                                className="card-body"))),

                                dbc.Card(dbc.CardBody(html.H5("Lost Sales (USD)",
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
            ]) 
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
    [Output("current_point","data"),
    Output("kpi-title","children")],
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

    if y_axis =="stockout":
        kpi_title = "Stockout Rate (%)"
    elif y_axis == "fillrate":
        kpi_title = "Fillrate (%)"

    for code in current_mix: 
        product = Product.objects.get(company_id = current_company, code = code)
        
        sim_index = current_mix[code]
        item = pd.DataFrame(SimulationSummary.objects.filter(safety_stock= safety_stock,
                stock_policy=stock_policy, company= current_company, 
                product= product, simulation_index =sim_index).values('avg_inventory_usd','avg_inventory_m3',
                'stockout','fillrate','total_demand_usd','total_shipments_usd'))

        if x_axis == 'avg_inventory_m3':    
            x_value += item.avg_inventory_m3[0]
        elif x_axis == "avg_inventory_usd":
            x_value += item.avg_inventory_usd[0]
        
        if y_axis == 'stockout':
            y_value += item.stockout[0]

        elif y_axis == "fillrate":
            y_value += item.total_shipments_usd[0]
            temp += item.total_demand_usd[0]

    if y_axis == 'stockout':
        y_value = y_value / len(current_mix)
    elif y_axis == "fillrate":
        y_value = 1 - y_value / temp

    fitness['x_value'] = x_value
    fitness['y_value'] = y_value

    return fitness, kpi_title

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
    
    current_total_shipments, selected_total_shipments = 0, 0
    current_lost_margin, selected_lost_margin = 0, 0
    
    for i, prod in enumerate(products):

        selected_scenario = OptimizationCombination.objects.get(opt_result=selected, product=prod)
        current_sim_index = current_mix[prod.code]

        selected_sim = SimulationSummary.objects.get(company = company,
        product= prod, safety_stock= safety_stock, stock_policy= stock_policy,
        simulation_index = selected_scenario.sim_index)

        current_sim = SimulationSummary.objects.get(company = current_company,
        product__code= prod.code, safety_stock= safety_stock, stock_policy= stock_policy,
        simulation_index = current_sim_index)

        current_total_shipments += current_sim.total_shipments_usd
        selected_total_shipments += selected_sim.total_shipments_usd

        current_lost_margin += current_sim.total_lost_sales_usd
        selected_lost_margin += selected_sim.total_lost_sales_usd

        if safety_stock=='service_level':
            product_data[i] = get_TableRow_service_level(prod, selected_sim, current_sim) 
        elif safety_stock=='days_of_supply':
            product_data[i] = get_TableRow_days_of_supply(prod, selected_sim, current_sim) 

    x_value = decimal.Decimal(current['x_value'])
    y_value = decimal.Decimal(current['y_value'])

    current_inventory = human_format(x_value)
    current_stockout = format_percentage(y_value)
    current_revenue =  human_format(current_total_shipments)
    current_gross_margin = human_format(current_lost_margin)

    selected_inventory = human_format(selected.x_value)
    selected_stockout = format_percentage(selected.y_value)
    selected_revenue =  human_format(selected_total_shipments)
    selected_gross_margin = human_format(selected_lost_margin)
    
    gap_inventory =  human_format(selected.x_value - x_value)
    gap_stockout = format_percentage(selected.y_value - y_value )
    gap_revenue = human_format(selected_total_shipments - current_total_shipments)
    gap_gross_margin = human_format(selected_lost_margin - current_lost_margin)

    dbc_product =  dbc.Table.from_dataframe(pd.DataFrame(product_data),striped=True, bordered=True, hover=True)

    return dbc_product, current_inventory, current_stockout, current_revenue, current_gross_margin,\
    selected_inventory, selected_stockout, selected_revenue , selected_gross_margin,\
    gap_inventory, gap_stockout, gap_revenue, gap_gross_margin

def get_TableRow_service_level(prod, selected_sim, current_sim):
    return {
        'Code': str(prod.code), 
        'Description': str(prod.description),  

        'Service Level - Current': format_percentage(current_sim.simulation_param), 
        'Inventory (Units) - Current': human_format(current_sim.avg_inventory), 
        'Inventory (USD) - Current': human_format(current_sim.avg_inventory_usd), 
        'Stockout Rate - Current': format_percentage(current_sim.stockout),  

        'Service Level - Selected': format_percentage(selected_sim.simulation_param), 
        'Inventory (Units) - Selected': human_format(selected_sim.avg_inventory), 
        'Inventory (USD) - Selected': human_format(selected_sim.avg_inventory_usd), 
        'Stockout Rate - Selected': format_percentage(selected_sim.stockout),  

        'Service Level - Gap': format_percentage(selected_sim.simulation_param - current_sim.simulation_param), 
        'Inventory (Units) - Gap': human_format(selected_sim.avg_inventory - current_sim.avg_inventory), 
        'Inventory (USD) - Gap': human_format(selected_sim.avg_inventory_usd - current_sim.avg_inventory_usd), 
        'Stockout Rate - Gap': format_percentage(selected_sim.stockout - current_sim.stockout) 
    }

def get_TableRow_days_of_supply(prod, selected_sim, current_sim):
    return {
        'Code':str(prod.code), 
        'Description': str(prod.description),  

        'DOS - Current': int(current_sim.simulation_param), 
        'Inventory (Units) - Current': human_format(current_sim.avg_inventory), 
        'Inventory (USD) - Current': human_format(current_sim.avg_inventory_usd), 
        'Stockout Rate - Current': format_percentage(current_sim.stockout),  

        'DOS - Selected': int(selected_sim.simulation_param), 
        'Inventory (Units) - Selected': human_format(selected_sim.avg_inventory), 
        'Inventory (USD) - Selected': human_format(selected_sim.avg_inventory_usd), 
        'Stockout Rate - Selected': format_percentage(selected_sim.stockout),  

        'DOS - Gap': int(selected_sim.simulation_param - current_sim.simulation_param),
        'Inventory (Units) - Gap': human_format(selected_sim.avg_inventory - current_sim.avg_inventory), 
        'Inventory (USD) - Gap': human_format(selected_sim.avg_inventory_usd - current_sim.avg_inventory_usd), 
        'Stockout Rate - Gap': format_percentage(selected_sim.stockout - current_sim.stockout) 
    }

def format_percentage(n, decimals=2):
    return str(round(n * 100, decimals)) + '%'

def human_format(n, decimals=2):
    millnames = ['', 'K', 'M', 'B', 'T', 'P', 'E', 'Z', 'Y']
    n = float(n)
    idx = max(0, min(len(millnames) - 1,
                        int(math.floor(0 if n == 0 else math.log10(abs(n)) / 3))))
    result = '{:.{decimals}f}'.format(n / 10**(3 * idx), decimals=decimals)
    return '{0}{dx}'.format(result, dx= millnames[idx])

def get_delta(before, after):
    return (float(after) - float(before)) / float(before) * 100

@app.callback(
    Output("tradeoff", "figure"),
    [Input("y-axis", "value"),
    Input("x-axis", "value"),
    Input("current_point","data"),
    Input("tradeoff", "hoverData"),
    Input("safety-stock","value"),
    Input("stock-policy","value")],
    state=[State("company_id","value")],
)
def show_graph(y_axis, x_axis, current, hoverData, safety_stock, stock_policy, company_id, *args, **kwargs):

    scatter = go.Figure()

    curve_name = {
        'NSGA2': 'Optimized',
        'same_cover': 'Same Cover',
    }

    for c in Company.objects.all():
        for classification in ['NSGA2','same_cover']:
            company = Company.objects.get(id=c.id)
            data = OptimizationResult.objects.filter(company=company,
            x_axis = x_axis, y_axis = y_axis, safety_stock= safety_stock,
            stock_policy= stock_policy, classification=classification).values('id','x_value','y_value')
            
            data = pd.DataFrame(data).sort_values('x_value')

            if not data.empty:
                scatter.add_trace(
                    go.Scatter(
                        x = data['x_value'].values.tolist(),
                        y= data['y_value'].values.tolist(),
                        meta = data['id'],
                        mode='lines+markers',
                        name= curve_name[classification],
                    )
                )

    scatter.add_trace(
            go.Scatter(
                x = [current['x_value']],
                y = [current['y_value']],
                meta = None,
                mode='markers',
                marker=dict(
                    color='black',
                    size=8),
                name="Current Scenario",
            ))

    if hoverData is None or hoverData['points'][0].get('meta') is None:
        pass
    else:
        scatter.add_annotation(
                x=hoverData['points'][0].get('x'),  # arrows' head
                y=hoverData['points'][0].get('y'),  # arrows' head
                ax=current['x_value'],  # arrows' tail
                ay=current['y_value'],  # arrows' tail
                xref='x',
                yref='y',
                axref='x',
                ayref='y',
                text='',  # if you want only the arrow
                showarrow=True,
                arrowhead=3,
                arrowsize=1,
                arrowwidth=1,
                arrowcolor='black'
                )

    scatter.update_layout(
        xaxis_title= XY_AXIS[x_axis],
        yaxis_title= XY_AXIS[y_axis],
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
            #if (company.id != 8 and company.id != 9): continue
            print(f'Optimizing:{company.description}')
            for safety_stock in ['service_level','days_of_supply']:
                for x_axis in ['avg_inventory_usd','avg_inventory_m3']:
                    for y_axis in ['stockout','fillrate']:
                        for classification in ['NSGA2','same_cover']:
                            print(f'{safety_stock},{x_axis},{y_axis}')
                            optimization_params = {
                                'company_id' : company.id,
                                'safety_stock': safety_stock,
                                'stock_policy': stock_policy,
                                'x_axis': x_axis,
                                'y_axis': y_axis,
                                'is_fixed_stock': is_fixed_stock,
                                'algorithm': classification,
                            }

                            TradeOffCurve(optimization_params).process()

        return True
