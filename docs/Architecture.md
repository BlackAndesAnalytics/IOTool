# Architecture
![Architecture](/../master/docs/images/architecture.png?raw=true)

## Features

### 1. Modular/Segregated Code architecture.
   - Code separated to individual single responsibility classes and methods.
   - Followed coding principles [SOLID](https://en.wikipedia.org/wiki/SOLID)
      - Single Responsibility
      - Open–closed principle
      - Liskov substitution principle
      - Interface segregation principle
      - Dependency inversion principle
   - Clean code principles 

### 2. Ease of Use.
  - Easy to understand code.
  - Easy to integrate new simulations [Reference](https://github.com/preranajakhotia/inventory_simulation/blob/master/docs/ADD_NEW_SIMULATION.md).
  - New developer can start work on first day it self.
  
### 3. Plug and Play simulations.
  - No need to understand complete code to add new simulation.
  - Just need to configure new simulations in Simulations Factory to integrate with UI.

### 4. Source of data does not matter.
  Simulation engine requires input in required parameters (BaseInputParams). It does not matter where the data is coming from.
  
![Sources](/../master/docs/images/connectors.png?raw=true)
   - We can read data from CSV, Database  or as user input and convert it to required format and pass to Simulation Engine.
### 5. Method and Class names are self explanatory.
Example: 
 - ServiceLevelSimulation - class name
 - target_stock() - Method name

### 6. Simulation engine is independent of framework.
  - We can use core engine using Python itself. We just need to pass input parameters in required format.
  - In Future we can integrate Simulation engine with any Python framework.
  - We can easily integrate with Flask or any other.

### 7. Standard Output
  Our Simulation engine generate standard output (BaseOutputParams). We can convert it to following depending on requirement
  - Expose JSON format API
  - Expose XML format API
  - Integrate with Dash-Plotly
  - Integrate with normal HTML, CSS and Javascript
  - Easy to integrate with Javascript Frameworks like React, Vue or Angular
 
### 8. Common code in single place(BaseSimulation).
 Common code for simulation is in single place. 
 - Flexible and Easy to change common logic for particular simulation.
   - Example of `warm_up_days` in `BaseSimulation.py`
     - ```python
        def warm_up_days(self) -> int:
           return self.lead_time + self.review_days
        ```
     - We can change logic in ServiceLevel Simulation than just need to define same method in `ServiceLevelSimulation.py`
     ```python
        def warm_up_days(self) -> int:
           return self.lead_time + 7
     ```
### 9. Easy to integrate New Simulation.
 We just need to define unique logic of new simulation like `targeted_stock()`, `moving_avg()` . No need to change single word/line in common logic (BaseSimulation).

### 10. Memory Optimized.
  For each Simulation we generating following data
  - Simulation Data (728 * 90 = 65520) array elements. Each element contains 21 values. 
  - (21 * 65520 = 1375920) elements
  - [Reference with old Tool](https://github.com/preranajakhotia/inventory_simulation/tree/master/profiling)

### 11. Documentation
   - Architecture Documentation
   - Add new Simulation Documentation
   - Database Architecture
   - Project Setup Architecture 
