STOCKOUT = "Stockout(%)"
FILLRATE = "Fillrate(%)"
US_DOLLAR = "US Dollar"
VOLUME = "Volume"

SERVICE_LEVEL = ("Service Level", "service_level")
DAYS_OF_SUPPLY = ("Days Of Supply", "days_of_supply")

STOCK_POLICY_OPTIONS = [{"label": "Periodic Review", "value":"periodic"},
                        {"label": "Min-Max", "value":"min_max"}]

SAFETY_STOCK_OPTIONS = [{"label": "Service Level", "value":"service_level"},
                        {"label": "Days Of Supply", "value":"days_of_supply"}]

PRODUCT_CODES = []

X_AXIS = {'avg_inventory_usd': 'Avg Inventory ($)', 'avg_inventory_m3': 'Avg Inventory (m3)' }
Y_AXIS = {"stockout": 'Stockout(%)', "fillrate": 'Fillrate(%)'}

XY_AXIS = {
    
    "stockout": 'Stockout(%)',
    "fillrate": 'Fillrate(%)',
    'simulation_param': 'Simulation Parameter',
    
    'avg_demand': 'Avg Demand (Units)',
    'avg_demand_usd': 'Avg Demand ($)',
    'avg_demand_m3': 'Avg Demand (m3)',

    'avg_inventory': 'Avg Inventory (Units)',
    'avg_inventory_usd': 'Avg Inventory ($)',
    'avg_inventory_m3': 'Avg Inventory (m3)',

    'avg_back_orders': 'Avg Backorders (Units)',
    'avg_lost_sales': 'Avg Lost Sales(Units)',

    'max_inventory': 'Max Inventory (Units)',
    'max_inventory_usd': 'Max Inventory ($)',
    'max_inventory_m3': 'Max Inventory (m3)',

    'total_inventory': 'Total Inventory(Units)',
    "total_sales": 'Total Sales (Units)',
    "total_sales_usd": 'Total Sales ($)',

    "total_demand": 'Total Demand (Units)',
    "total_demand_usd": 'Total Demand ($)',

    'total_shipments': 'Total Shipments (Units)',
    'total_shipments_usd': 'Total Shipments ($)',

    "total_lost_sales": 'Total Lost Sales (Units)',
    "total_lost_sales_usd": 'Total Lost Sales ($)',
}

BOX_HEADING = {
    "font-size": 15,
    "color": "white",
    "background-color": "black",
    "text-align": "center",
}
BOX_INNER_PROP = {"margin-bottom": 15}
