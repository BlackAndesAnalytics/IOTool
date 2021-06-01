import math
from dataclasses import dataclass
import pandas as pd

from inventory_simulation.apps.inventory.simulations.stats import generate_fit_list

COLUMNS = [
    "us_dollar",
    "volume",
    "stockout",
    "fillrate",
]

"""
	Graph class for calculation related to graph values.
	1. Take input x-axis and y-axis from UI.
	2. Generate graph data depending on selected column specified in above constant COLUMNS
	3. Returns data frame of graph values
"""


@dataclass
class Graph:
    x_axis = "avg_inventory"
    y_axis = "avg_stockout"
    summary = pd.DataFrame(columns=COLUMNS)
    simulations_summary = []
    fit = []
    nsim = 0

    def add(self, simulations_summary: list):
        self.simulations_summary = simulations_summary
        self.nsim = len(self.simulations_summary)
        # self.fit = generate_fit_list(
        #     self.get_selected_columns(self.x_axis),
        #     self.get_selected_columns(self.y_axis),
        #     self.get_log_of_column(self.x_axis),
        #     self.get_log_of_column(self.y_axis),
        #     self.nsim,
        # )
        self.process()
        self.summary = pd.DataFrame(self.process(), columns=COLUMNS)

    def process(self):
        return list(
            map(
                lambda simulation_data: self.generate_row(simulation_data),
                self.simulations_summary,
            )
        )

    def generate_row(self, simulation_data: dict) -> dict:
        return dict(
            zip(
                COLUMNS,
                [
                    simulation_data["inventory_usd"],
                    simulation_data["max_inventory"],
                    simulation_data["stockout"],
                    simulation_data["fillrate"],
                ],
            )
        )

    def get_selected_columns(self, column_name: str):
        return list(map(lambda s: s[column_name], self.simulations_summary))

    def get_log_of_column(self, column_name: str):
        return list(
            map(
                lambda s: self.get_logarithm_value(s[column_name]),
                self.simulations_summary,
            )
        )

    def get_logarithm_value(self, value):
        return math.log(value) if value > 0 else 0
