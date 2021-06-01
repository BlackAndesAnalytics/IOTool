from dataclasses import dataclass

from .base_simulation import BaseSimulation

"""
	Engine executes given simulation
	1. Simulation Engine which triggers simulation.
	2. It accepts different simulation (DOS/Service) class and executes.
	3. Each simulation class must be inherited from Base Simulation 
"""


@dataclass
class Engine:

    simulation: BaseSimulation

    def run(self):
        return self.simulation.run()
