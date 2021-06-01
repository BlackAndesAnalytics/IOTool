from companies.models import ProductParameters, ProductSale, SimulationParameters, ProductForecast

from inventory.simulations.service_level import (
    ServiceLevelSimulationParams,
    ServiceLevelSimulation,
)
from inventory_simulation.apps.inventory.simulations.simulation_factory import (
    SimulationFactory,
)
from inventory.simulations.user_params import UserParams

"""
	1. simulation_service interface between Simulation Engine and UI.
	2. Its converts User Inputs to Simulation inputs.
	3. Executes Simulation engine.
	4. Returns Standard Output from simulation 
"""

def simulation_service(user_params: UserParams):
    print(user_params)

    product_params = ProductParameters.objects.get(
        company_id= user_params.company_code, code=user_params.product_code
    )
    sales = ProductSale.objects.sales(product_id= product_params.id, company_id = user_params.company_code )
    forecast =  ProductForecast.objects.forecasts(product_id = product_params.id, company_id = user_params.company_code)

    simulation_params = SimulationParameters.objects.filter_company_params(
        user_params.safety_stock, company_id= user_params.company_code
    )

    input = ServiceLevelSimulationParams(
        product_id= user_params.product_code,
        company_id= user_params.company_code,
        product_parameters=product_params,
        simulation_parameters=simulation_params,
        product_sales=sales,
        product_forecast=forecast,
        user_params=user_params,
        is_fixed_stock=user_params.is_fixed_stock,
        kwargs = {},
    )

    simulation = SimulationFactory.get(user_params.safety_stock, input)

    return simulation.run()
