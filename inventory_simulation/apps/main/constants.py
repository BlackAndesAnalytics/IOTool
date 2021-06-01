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

X_AXIS = {"us_dollar": US_DOLLAR, "volume": VOLUME}

Y_AXIS = {"stockout": STOCKOUT, "fillrate": FILLRATE}

BOX_HEADING = {
    "font-size": 15,
    "color": "white",
    "background-color": "black",
    "text-align": "center",
}
BOX_INNER_PROP = {"margin-bottom": 15}
