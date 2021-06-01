from dataclasses import dataclass
from typing import List, Dict

from companies.managers import ProductParams, ProductSales, ProductForecasts

from .user_params import UserParams

"""
	Base input Class/Interface for simulation input.
	attributes:
		company_id: Selected company ID
		product_id: Selected product ID
		product_parameters: Selected product planning, financial and simulation parameters
		simulation_parameters: Simulation parameters. Example DaysOf Supply or Service Level
		product_sales: Product Sales History data
	1. Its interface/base class for all input parameter classes.
	2. Its common for all simulations.
	3. Specific input for specific simulation. We need to define new class and inherit this class.
"""


@dataclass(frozen=True)
class BaseInputParams:
    __slots__ = [
        "company_id",
        "product_id",
        "kwargs",
        "product_parameters",
        "simulation_parameters",
        "product_sales",
        "product_forecast",
    ]
    company_id: int
    product_id: int
    kwargs: Dict
    product_parameters: ProductParams
    simulation_parameters: List
    product_sales: ProductSales
    product_forecast: ProductForecasts
    is_fixed_stock: bool
    user_params: UserParams
