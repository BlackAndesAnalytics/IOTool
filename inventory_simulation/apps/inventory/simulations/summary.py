import decimal
from dataclasses import dataclass
from typing import List

import pandas as pd

from inventory_simulation.apps.companies.managers import SimulationParam


@dataclass
class SummaryParams:
    data: List
    simulation_param: SimulationParam
    param: float  # Days of supply or Service level
    start_day: int
    eligible: bool
    unit_price: float
    selling_price: float
    volume: float


"""
    Summary table class.
    1. Generates summary table displayed on UI.
    2. It calculates avg and sum of columns which is required for graph generation.
    3. It takes parameter as SummaryParams.
    4. Each simulation result i.e each simulation output(day wise) is appended.
    5. `get_sum_for_summary` and `get_avg_for_summary` methods return sum or avg of selected column.
"""


@dataclass()
class Summary:
    summary = []
    data = []
    summary_start_day = 0
    is_eligible_for_summary = False
    simulations = pd.DataFrame()

    def __init__(self):
        self.summary = []
        self.data = []

    """
    Calculate sum of column
    """

    def get_sum_for_summary(self, column: str):
        return (self.data.iloc[self.summary_start_day :, self.data.columns.get_loc(column)].sum()
            if self.is_eligible_for_summary
            else 0
        )

    """
    Calculates avg of column
    """

    def get_avg_for_summary(self, column: str):
        return (self.data.iloc[self.summary_start_day :, self.data.columns.get_loc(column)].mean()
            if self.is_eligible_for_summary
            else 0
        )

    """
    Max value in column
    """

    def get_max_for_summary(self, column: str):
        return (self.data.iloc[self.summary_start_day :, self.data.columns.get_loc(column)].max()
            if self.is_eligible_for_summary
            else 0
        )

    """
    Append each day simulation output to summary
    """

    async def add(self, params: SummaryParams):
        self.data = pd.DataFrame(params.data)
        self.simulations = self.simulations.append(self.data)
        self.is_eligible_for_summary = params.eligible
        self.summary_start_day = params.start_day

        avg_demand = self.get_avg_for_summary("required_units")
        avg_demand_usd = avg_demand * params.unit_price
        avg_demand_m3 = avg_demand * params.volume

        avg_inventory = self.get_avg_for_summary("inventory_at_end_of_date")
        avg_inventory_usd = avg_inventory * params.unit_price
        avg_inventory_m3 = avg_inventory * params.volume

        avg_backorder = self.get_avg_for_summary("backlog_at_end_of_date")
        avg_lost_sales = self.get_avg_for_summary("lost_sales")

        max_inventory = self.get_max_for_summary("inventory_at_end_of_date")
        max_inventory_usd = max_inventory * params.unit_price
        max_inventory_m3 = max_inventory * params.volume
        total_inventory = self.get_sum_for_summary("inventory_at_end_of_date")

        total_sales = self.get_sum_for_summary("shipments")
        total_sales_usd = self.get_sum_for_summary("shipments") * params.selling_price

        total_demand = self.get_sum_for_summary("required_units")
        total_demand_usd = self.get_sum_for_summary("required_units") * params.selling_price

        total_shipments = self.get_sum_for_summary("on_time_shipments")
        total_shipments_usd = total_shipments * params.selling_price

        total_lost_sales = self.get_sum_for_summary("lost_sales")
        total_lost_sales_usd = total_lost_sales * params.selling_price
        
        fillrate = total_shipments_usd/ total_demand_usd
        stockout = self.get_avg_for_summary("stockout")

        self.summary.append(
            {
                "simulation_index": params.simulation_param.index,
                "simulation_param": params.simulation_param.value,

                'avg_demand': avg_demand,
                'avg_demand_usd': avg_demand,
                'avg_demand_m3': avg_demand_m3,

                "avg_inventory": avg_inventory,
                "avg_inventory_usd": avg_inventory_usd,
                "avg_inventory_m3": avg_inventory_m3,

                "avg_back_orders": avg_backorder,
                "avg_lost_sales": avg_lost_sales,

                "max_inventory": max_inventory,
                "max_inventory_usd": max_inventory_usd,
                "max_inventory_m3": max_inventory_m3,
                "total_inventory": total_inventory,

                "total_sales": total_sales,
                "total_sales_usd": total_sales_usd,

                "total_demand": total_demand,
                "total_demand_usd": total_demand_usd,

                'total_shipments': total_shipments,
                'total_shipments_usd': total_shipments_usd,

                "total_lost_sales": total_lost_sales,
                "total_lost_sales_usd": total_lost_sales_usd,

                "fillrate": fillrate,
                "stockout": stockout,
            }
        )

    def process(self): 
        return (
            pd.DataFrame(self.summary),
            self.simulations,
        )
