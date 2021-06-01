from dataclasses import dataclass

"""
	User Parameter Class
	1. Class to accept user parameters from UI.
	2. Its interface between UI and Simulation Service.
	3. Simulation Service accepts input in this format.
	4. Attributes are self explanatory. 
"""


@dataclass
class UserParams:
    product_code: int = 0
    company_code: int = 0
    stock_policy: str = ""  # periodic or min-max
    safety_stock: str = ""  # days_of_supply or service_level
    is_fixed_stock: bool = False

@dataclass
class SimulationParams:
    min_maxPercent_day_1: float = 0.01
    min_simulation_days: int = 56
    num_days: int = 728
