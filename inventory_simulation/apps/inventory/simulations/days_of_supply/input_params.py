from dataclasses import dataclass

from inventory.simulations.base_input_params import BaseInputParams


@dataclass(frozen=True)
class DayaOfSupplySimulationParams(BaseInputParams):
    pass
