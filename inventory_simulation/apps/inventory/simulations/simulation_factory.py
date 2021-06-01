import dependency_injector.providers as providers

from .base_input_params import BaseInputParams
from .service_level import ServiceLevelSimulation
from .days_of_supply import DaysOfSupplySimulation
from .engine import Engine

"""
	Simulation Factory
	1. Factory method to select simulation type.
	2. Instantiate selected simulation type from UI.
	3. Returns simulation instance which used in simulation engine.
	4. Raise the exception/error for invalid simulation type.
"""
simulation_factory = providers.FactoryAggregate(
    service_level=providers.Factory(ServiceLevelSimulation),
    days_of_supply=providers.Factory(DaysOfSupplySimulation),
)


"""
	1. Get the simulation instance from simulation factory.
	2. Execute the simulation through simulation engine.
"""


class SimulationFactory:
    @classmethod
    def get(cls, simulation_name: str, params: BaseInputParams):
        return Engine(simulation_factory(simulation_name, params))
