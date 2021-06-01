from dataclasses import dataclass
from typing import List
from .user_params import UserParams

"""
	Base Class/Interface for output of simulation result.
	attributes:
		user_params: Returns user entered values through UI
		summary_table: Each simulation parameter output. Display as table on UI 
		graph_table: saves values to show on graph. Display using graph on UI
		simulation_table: Simulation Data. Displayed on UI using graph.
	1. Its base/parent class for all output classes
	2. If we need to change in any out params in future we need to inherit this class.
"""


@dataclass
class BaseOutputParams:
    user_params: UserParams
    summary_table: List
    graph_table: List
    simulation_table: List
