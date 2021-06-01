import abc
import asyncio
import decimal
import functools
import pandas as pd
import numpy as np

from companies.models import Company, Product
from companies.managers import SimulationParam, ProductSale

from django.conf import settings
from .base_input_params import BaseInputParams
from .base_output_params import BaseOutputParams
from .graph import Graph
from .summary import Summary, SummaryParams
from .utils import round_superior

from inventory.models import SimulationSummary,SimulationResult

from ..common.required_units import RequiredUnit
from ..common.forecast_units import ForecastUnit

"""
	Base Simulation is Interface/Base/Parent class.
	1. Its Base class for all simulations.
	2. Individual(DaysOfSupply/ServiceLevel) Simulation class must inherit BaseSimulation Class.
	3. It handles all the InputParameters.
	4. It also handles generating values like warm_up_days, forecast_lt_rp values
	5. The methods tagged with `@abc.abstractmethod` must be defined in children class like DaysOfSimulation and ServiceLevelSimulation.
	6. `simulate()` method generates the simulation data for each simulation param for product history.
		Example: DaysOfSupplySimulation. 
		For each day we generate simulation data from prod history (90 days * 728 days product history)
	7. `run()` method executed by simulation engine 
"""


class BaseSimulation(metaclass=abc.ABCMeta):
    """
    Declare interface common functions for all simulations
    """

    params: BaseInputParams
    backlog_defection: float = 1 / 100
    in_transit_at_end_of_date: float = 0
    in_transit_at_start_of_date: float = 0
    inventory_at_end_of_date: float = 0
    inventory_at_start_of_date: float = 0
    backlog_at_start_of_date: float = 0
    backlog_at_end_of_date: float = 0
    day: int = 0
    first_day = 0
    simulations = []  # simulation for single simulation param
    simulation_data_frame = []
    target_stock_value = 0
    simulation_param = {}
    required_quantity = 0
    simulation_summary = []
    

    @property
    def fixed_lot_size(self) -> int:
        return int(self.params.product_parameters.lot_size_multiple)

    @property
    def lead_time(self) -> int:
        return float(self.params.product_parameters.lead_time)

    @functools.cached_property
    def lead_time_standard_deviation(self):
        return float(self.params.product_parameters.lead_time_std)


    @property
    def is_fixed_stock(self):
        return bool(self.params.user_params.is_fixed_stock)

    @property
    def simulation_params_length(self):
        return len(self.params.simulation_parameters)

    @functools.cached_property
    def more_warm_up_days(self) -> int:
        return self.first_day + self.params.product_parameters.warm_up_days

    @functools.cached_property
    def warm_up_days(self) -> int:
        #return self.lead_time + self.review_days
        return 90

    @functools.cached_property
    def review_days(self) -> int:
        return int(self.params.product_parameters.review_period_days)


    @property
    def forecast_lt_rp(self) -> int:
        start_day = self.day
        end_day = start_day + int(self.lead_time) + self.review_days + 1
        return self.forecast_units.fc(start_day,end_day)

    def rounded_ordered(self) -> int:
        
        if self.day % self.review_days != 0:
            return 0
        
        order = max(0,(self.forecast_lt_rp + self.target_stock_value + self.backlog_at_start_of_date 
            - self.inventory_at_start_of_date - self.in_transit_at_start_of_date)) 
        
        return round_superior(order, int(self.fixed_lot_size))

    @property
    def receipts(self) -> int:
        return int(self.get_value_by_index(int(self.day - self.lead_time - 1), "rounded_order") 
            if self.day > self.lead_time else 0)

    @property
    def stockout(self) -> int:
        return 1 if self.inventory_at_end_of_date == 0 else 0

    @functools.cached_property
    def selling_price(self):
        return float(self.params.product_parameters.selling_price)

    @functools.cached_property
    def volume(self):
        return float(self.params.product_parameters.volume)

    @property
    def unit_price(self):
        return float(self.params.product_parameters.unit_cost)

    def shipments(self, receipts: int):
        return min(
            self.required_quantity + self.backlog_at_start_of_date,
            self.inventory_at_start_of_date + receipts)

    def on_time_shipments(self, receipts:int) -> int:
        return max(0, receipts - self.backlog_at_start_of_date)

    def get_value_by_index(self, index: int, column: str):
        return self.simulations[index][column] if self.simulation_length > 0 else 0

    @property
    def simulation_length(self):
        return self.simulations.__len__()

    @property
    def required_units_avg(self) -> float:
        # days = min(self.day, self.max_moving_average_days)
        days = min(self.day, 30)
        start_day = self.day - days
        return self.required_units.avg(start_day, self.day)



    """
    Should be implemented on specific simulation  
    """

    @abc.abstractmethod
    def moving_avg(self):
        raise NotImplementedError


    @abc.abstractmethod
    def target_stock(self, simulation_param: SimulationParam, sale: ProductSale):
        raise NotImplementedError


    @abc.abstractmethod
    def forecast_days(self):
        raise NotImplementedError

    """
    Verify current simulation is eligible for summary generation
    """

    @property
    def is_eligible_for_summary(self):
        # days = self.params.product_parameters.number_of_days
        # return (days - self.first_day_occurred - self.warm_up_days) >= self.params.product_parameters.min_simulation_days
        return True

    """
    Should be implemented on specific simulation  
    """

    @property
    def summary_start_day(self):
        return int(self.first_day + self.warm_up_days)

    """
    Simulates data for each simulation param * sales day  
    """

    def simulate(self):
        for index, simulation_param in enumerate(self.params.simulation_parameters):
            self.simulation_param = simulation_param
            self.simulations = []
            for day, sale in enumerate(self.params.product_sales.sales):
                # if day == self.params.product_parameters.number_of_days + 1: break
                self.required_quantity = float(sale.quantity)
                self.forecast_unit = self.forecast_units.forecast[day] 
                self.day = day
                self.inventory_at_start_of_date = self.inventory_at_end_of_date
                self.in_transit_at_start_of_date = self.in_transit_at_end_of_date
                self.backlog_at_start_of_date = self.backlog_at_end_of_date
                
                self.target_stock_value = self.target_stock(simulation_param)
                
                orders = self.rounded_ordered()
                receipts = self.receipts
                shipments = self.shipments(receipts)
                
                self.inventory_at_end_of_date = (self.inventory_at_start_of_date + receipts - shipments)
                self.in_transit_at_end_of_date = (self.in_transit_at_start_of_date + orders - receipts)
                self.backlog_at_end_of_date = (self.backlog_at_start_of_date + self.required_quantity - shipments)
                # lost_sales = ( self.backlog_at_start_of_date + self.required_quantity - shipments) * self.backlog_defection
                lost_margin = max(0, self.required_quantity - shipments) * (self.selling_price - self.unit_price)
                
                self.simulations.append(
                    {
                        "index": index,
                        "day": day,
                        "first_day": self.first_day,
                        "date": sale.date,
                        "required_units": self.required_quantity,
                        "forecast_units": self.forecast_unit,
                        "forecast_lt_rp": self.forecast_lt_rp,
                        "target_stock": self.target_stock_value,
                        "simulation_param": simulation_param.value,
                        "inventory_at_start_of_date": self.inventory_at_start_of_date,
                        "in_transit_at_start_of_date": self.in_transit_at_start_of_date,
                        "backlog_at_start_of_date": self.backlog_at_start_of_date,
                        "rounded_order": orders,
                        "receipts": receipts,
                        "shipments": shipments,
                        "inventory_at_end_of_date": self.inventory_at_end_of_date,
                        "in_transit_at_end_of_date": self.in_transit_at_end_of_date,
                        "backlog_at_end_of_date": self.backlog_at_end_of_date,
                        "stockout": self.stockout,
                        "lost_margin":lost_margin,
                        "on_time_shipments":  self.on_time_shipments(receipts),
                    }
                )

            self.backlog_at_end_of_date = 0
            self.in_transit_at_end_of_date = 0
            self.inventory_at_end_of_date = 0
            self.target_stock_value = 0

            asyncio.run(
                self.summary.add(
                    params= SummaryParams(
                        data=self.simulations,
                        start_day=self.summary_start_day,
                        simulation_param=self.simulation_param,
                        eligible=self.is_eligible_for_summary,
                        unit_price=self.unit_price,
                        selling_price=self.selling_price,
                        param=self.params.user_params.safety_stock,
                        volume=self.volume,
                    )
                )
            )


            

    """
    Execute simulations for each simulation param on product sales history.
        1. Generates summary table with Summary Class
        2. Generates Graph data with Graph Class
    """

    def run(self):
        print("Simulation started")

        graph = Graph()
        self.required_units = RequiredUnit(list(map(lambda sale: float(sale.quantity), self.params.product_sales.sales)))
        self.forecast_units = ForecastUnit(list(map(lambda item: float(item.forecast), self.params.product_forecast.forecasts)))
        
        self.summary = Summary()
        self.simulation_data_frame = pd.DataFrame()
        self.simulation_summary = []

        self.first_day = self.required_units.first_day(0.01)        
        self.simulate()

        summary, simulations = self.summary.process()

        self.save_simulation(simulations)
        self.save_summary(summary)

    
    @staticmethod
    def get_simulation_result(row):
        return {
        "index": row["index"],
        "day": row["day"],
        "first_day": row["first_day"],
        "date": row["date"],
        "demand": row["required_units"],
        "forecast": row["forecast_units"],
        "inventory": row["inventory_at_end_of_date"],
        "backorder": row["backlog_at_end_of_date"],
    }

    def save_simulation(self,simulation):
        entries = []
        company_id = self.params.company_id
        product_id = self.params.product_id
        safety_stock = self.params.user_params.safety_stock
        stock_policy = self.params.user_params.stock_policy
        company= Company.objects.get(id=company_id)
        product = Product.objects.get(company_id=company_id, code=product_id)
        
        SimulationResult.objects.filter(company=company_id, product=product.id, 
        safety_stock=safety_stock, stock_policy=stock_policy).delete()

        for row in simulation.to_dict('records'):
            entry = self.get_simulation_result(row)
            entry['company']= company
            entry['product']= product
            entry['safety_stock'] = safety_stock
            entry['stock_policy'] = stock_policy
            entries.append(SimulationResult(**entry))
        SimulationResult.objects.bulk_create(entries)


    def save_summary(self,summary):
        entries = []
        company_id = self.params.company_id
        product_id = self.params.product_id
        product_id = self.params.product_id
        safety_stock = self.params.user_params.safety_stock
        stock_policy = self.params.user_params.stock_policy
        company= Company.objects.get(id=company_id)
        product = Product.objects.get(company_id=company_id, code=product_id)

        SimulationSummary.objects.filter(company=company_id, product=product.id, 
        safety_stock=safety_stock, stock_policy=stock_policy).delete()
        
        for row in summary.to_dict('records'):
            entry = row
            entry['company']= company
            entry['product']= product
            entry['safety_stock'] = safety_stock
            entry['stock_policy'] = stock_policy
            entries.append(SimulationSummary(**entry))
        SimulationSummary.objects.bulk_create(entries)