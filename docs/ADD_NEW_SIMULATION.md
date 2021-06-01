# Add New Simulation

## Step 1: Directory Structure

    1. Create new package in inventory -> simulations with simulation name.
        Example: Service Level Simulation
            inventory_simulation/apps/inventory/simulations/service_level
    2. Create new following Files inside new package
        a. input_params.py (optional) : Parameters are different from base input params
        b. simulation.py (mandatory) : for simulation

## Step 2: Input_params.py (optional)

    a. Inherit base input params
        Example:
            @dataclass(frozen=True)
             class ServiceLevelSimulationParams(BaseInputParams):
                service_level = []

    Note ->  Only if new parameters required

## Step 3: Implementing new simulation (simulation.py)

In simulation.py define class with new simulation name.

- Need to inherit BaseSimulation
- Declare required methods `moving_avg(), target_stock() and forecast_value()`

Example: Service Level Simulation

```python
    @dataclass
    class Simulation(BaseSimulation):
        params: ServiceLevelSimulationParams

        def moving_avg(self):
            return self.required_units_avg

        @property
        def fixed_stock(self):
            return int(self.fixed_lot_size) if self.is_fixed_stock else 0

        def target_stock(self, simulation_param: SimulationParam, sale: ProductSale):
            if len(self.simulations) > 0:
                return self.target_stock_algorithm(
                    (
                        (self.lead_time * self.required_units_sd)
                        + (self.forecast_lt_rp * self.lead_time_standard_deviation) ** 2
                    )
                )
            else:
                return self.target_stock_algorithm(self.lead_time)

        def forecast_days(self):
            pass

        def target_stock_algorithm(self, total: float):
            return round(self.probability_density * math.sqrt(total) + self.fixed_stock)
```

### Step 4: Add simulation to factory.

Open simulation_factory.py(`inventory_simulation/apps/inventory/simulations/simulation_factory.py`) file.

- Add new simulation to factory as defined in previous step.

Example: Service Level Simulation

```python
simulation_factory = providers.FactoryAggregate(
    service_level=providers.Factory(ServiceLevelSimulation),
    days_of_supply=providers.Factory(DaysOfSupplySimulation),
)
```

### Step 5: Simulation Service.

Simulation Service connects Database and User parameters with Simulation.

- Fetch simulation params, product parameters from databse.
- Fetch user parameters
- Pass both parameters to Simulation factory which is defined in STEP4.

Example: Service Level

```python
def simulation_service(user_params: UserParams):
	product_params = ProductParameters.objects.get(
        company_id=1, code=user_params.product_code
	)
	sales = ProductSale.objects.sales(product__code=user_params.product_code)
	simulation_params = SimulationParameters.objects.filter_company_params(
		user_params.safety_stock, company_id=1
	)

	params = BaseInputParams(
		product_id=user_params.product_code,
		company_id=1,
		product_parameters=product_params,
		simulation_parameters=simulation_params,
		product_sales=sales,
		kwargs={ },
		is_fixed_stock=False,
		user_params=user_params,
	)

	simulation = SimulationFactory.get(user_params.safety_stock, params)

	return simulation.run()
```

### Step 6: If any changes in User parameters (optional)

Update user_params.py(`inventory_simulation/apps/inventory/simulations/user_params.py`)

Example:

```python
@dataclass
class UserParams:
    product_code: int
    company_code: int
    moving_avg_time: int
    lead_time: int
    lead_time_standard_deviation: int
    minimum_order_quantity: int
    review_period: int
    safety_stock_units: int
    cost: int
    gross_margin: int
    unserved_backorders: int
    safety_stock: str = ""  # days_of_supply or service_level
    y_axis: str = ""
    x_axis: str = ""
    is_fixed_stock: bool = False
    new_parameter: str
```
