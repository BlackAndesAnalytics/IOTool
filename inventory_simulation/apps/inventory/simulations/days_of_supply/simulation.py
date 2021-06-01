from dataclasses import dataclass

from companies.managers import SimulationParam, ProductSale
from inventory.simulations import BaseSimulation

from .input_params import DayaOfSupplySimulationParams


@dataclass
class Simulation(BaseSimulation):
    params: DayaOfSupplySimulationParams

    def moving_avg(self):
        return self.forecast_days()

    @property
    def fixed_stock(self):
        return int(self.fixed_lot_size) if self.is_fixed_stock else 0

    def forecast_days(self):
        return self.required_units_avg

    def target_stock(self, simulation_param: SimulationParam):
        start_day = self.day
        end_day = start_day + int(simulation_param.value)
        return self.forecast_units.fc(start_day,end_day)

