import math
from dataclasses import dataclass
from inventory_simulation.apps.companies.managers import SimulationParam, ProductSale
from inventory_simulation.apps.inventory.simulations import BaseSimulation
from .input_params import ServiceLevelSimulationParams
import scipy.stats as st
import numpy as np

@dataclass
class Simulation(BaseSimulation):

    params: ServiceLevelSimulationParams

    def moving_avg(self):
        return self.forecast_days()

    @property
    def fixed_stock(self):
        return int(self.fixed_lot_size) if self.is_fixed_stock else 0

    def target_stock(self, simulation_param: SimulationParam):
        
        #Z-score
        z = st.norm.ppf(float(self.simulation_param.value))

        #Day index
        lr = int(self.lead_time) + self.review_days
        day = self.day + 1
        day_minus_lr = max(day - lr, 0)
        day_plus_lr = min(day + lr, len(self.required_units.units))

        #Error of forecast - Variance of demand over lead time and review period
        units = self.required_units.units[day_minus_lr:day]
        forecast = self.forecast_units.forecast[day_minus_lr:day]
        rmse_error = np.sqrt(((forecast - units) ** 2).mean())

        #Expected and sum of demand over leadtime and review period
        mu = self.forecast_units.forecast[day:day_plus_lr].sum()/lr

        #Variability of lead_time
        sd_lr = self.lead_time_standard_deviation

        #Volatility of demand over lead time + review period (Check_second_term)
        sigma_lr = math.sqrt(self.lead_time * rmse_error**2 + (mu*sd_lr)**2)
        
        return z * sigma_lr + self.fixed_stock

    def forecast_days(self):
        return self.required_units_avg

    def target_stock_algorithm(self, total: float):
        
        return 

