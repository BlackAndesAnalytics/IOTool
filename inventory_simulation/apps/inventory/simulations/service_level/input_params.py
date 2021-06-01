from dataclasses import dataclass

from inventory.simulations.base_input_params import BaseInputParams


@dataclass(frozen=True)
class ServiceLevelSimulationParams(BaseInputParams):
    pass
    # __slots__ = ["service_level"]
    # service_level: float
