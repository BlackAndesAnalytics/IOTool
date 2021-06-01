from companies.models import ProductParameters, ProductSale, SimulationParameters

from inventory.simulations.days_of_supply import (
    DayaOfSupplySimulationParams,
    DaysOfSupplySimulation,
)
from inventory_simulation.apps.inventory.simulations.simulation_factory import (
    SimulationFactory,
)


def test_days_of_supply():
    product_params = ProductParameters.objects.get(company_id=1, id=1)

    sales = ProductSale.objects.sales(product_id=1)
    simulation_params = SimulationParameters.objects.filter_company_params(
        "days_of_supply", company_id=1
    )

    input = DayaOfSupplySimulationParams(
        product_id=1,
        company_id=1,
        product_parameters=product_params,
        simulation_parameters=simulation_params,
        product_sales=sales,
        kwargs={},
        is_fixed_stock=False,
    )

    simulation = SimulationFactory.get("days_of_supply", input)

    return simulation.run()
