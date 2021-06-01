### Memory & Time Profiling

#### Platform: Heroku
#### Browser: Chrome
- [New Tool URL](https://inventorysimulation.herokuapp.com/)
- [Old Tool URL](https://proyectodemo-demo.herokuapp.com/)

#### Parameters:
    Simulation Params :  90
    Sales Day:  728
    Product Code:  8800747
    Service Type:  Service Level

#### Results:
|   | Size/Memory | Time(sec)
| ------------- | ------------- | ---- |
| Old Tool  | 40.5MB  | 23.07
| New Tool  | 107KB  | 8.71
   
#### Note: Data taken from browser. Time may change depending on network
### New Tool
![ScreenShot](/../master/profiling/new_tool.png?raw=true)

### Old Tool
![ScreenShot](/../master/profiling/old_tool.png?raw=true)


### More the data size means it takes more time to download and load.


## Profiling
Tool:  [Profilhooks]( https://pypi.org/project/profilehooks/)

### Time Profiling for new tool

#### Case 1
    Case 1:
    Simulation Params :  90
    Number of Days:  728
    Product Code:  8800747
    Service Type:  Service Level
    
#### Case 2:
    Simulation Params :  90
    Number of Days:  1228
    Product Code:  8800747
    Service Type:  Service Level

#### Results

| Tools  | Case |  Time(Sec) | 
| -------| ------------- | ----- |
| New tool  | `Case 1`  |  6.9|
|           | `Case 2`|   12.1|

##### NOTE
For old tool I need to add profiler and check and also need to upload sales data for 1400 days.

#### Result of profiler for case 1
```bash
ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.712    0.712    6.906    6.906 base_simulation.py:244(simulate)
       91    0.002    0.000    4.413    0.048 runners.py:8(run)
      182    0.001    0.000    4.356    0.024 base_events.py:573(run_until_complete)
      182    0.002    0.000    4.349    0.024 base_events.py:546(run_forever)
      364    0.005    0.000    4.345    0.012 base_events.py:1769(_run_once)
      364    0.001    0.000    4.316    0.012 events.py:79(_run)
      364    0.001    0.000    4.315    0.012 {method 'run' of 'Context' objects}
       91    0.192    0.002    4.310    0.047 summary.py:60(add)
       91    0.001    0.000    3.010    0.033 frame.py:7603(append)
       91    0.001    0.000    3.009    0.033 concat.py:70(concat)
       91    0.007    0.000    1.705    0.019 concat.py:456(get_result)
       91    0.150    0.002    1.687    0.019 concat.py:31(concatenate_block_managers)
       91    0.003    0.000    1.303    0.014 concat.py:295(__init__)
      182    0.001    0.000    1.248    0.007 generic.py:5207(_consolidate)
      182    0.000    0.000    1.247    0.007 generic.py:5199(_consolidate_inplace)
      182    0.001    0.000    1.246    0.007 generic.py:5188(_protect_consolidate)
      182    0.001    0.000    1.245    0.007 generic.py:5202(f)
     1183    0.010    0.000    1.137    0.001 concat.py:306(_concatenate_join_units)
      182    0.000    0.000    0.993    0.005 managers.py:932(consolidate)
      181    0.001    0.000    0.986    0.005 managers.py:948(_consolidate_inplace)
       90    0.002    0.000    0.975    0.011 managers.py:1856(_consolidate)
      270    0.535    0.002    0.949    0.004 managers.py:1873(_merge_blocks)
    66248    0.241    0.000    0.872    0.000 simulation.py:27(target_stock)
      182    0.003    0.000    0.798    0.004 frame.py:440(__init__)
5343/4983    0.718    0.000    0.783    0.000 {built-in method numpy.core._multiarray_umath.implement_array_function}
     1710    0.005    0.000    0.714    0.000 <__array_function__ internals>:2(concatenate)
     1183    0.004    0.000    0.567    0.000 concat.py:316(<listcomp>)
     2353    0.014    0.000    0.562    0.000 concat.py:233(get_reindexed_values)
     2353    0.032    0.000    0.529    0.000 algorithms.py:1586(take_nd)
       91    0.001    0.000    0.503    0.006 construction.py:498(to_arrays)
       91    0.007    0.000    0.502    0.006 construction.py:609(_list_of_dict_to_arrays)
   141869    0.181    0.000    0.474    0.000 base_simulation.py:85(forecast_lt_rp)
     1349    0.013    0.000    0.449    0.000 concat.py:110(concat_compat)
      180    0.000    0.000    0.378    0.002 <__array_function__ internals>:2(vstack)
      180    0.001    0.000    0.377    0.002 shape_base.py:223(vstack)
   208117    0.081    0.000    0.331    0.000 simulation.py:13(moving_avg)
       91    0.003    0.000    0.312    0.003 construction.py:709(_convert_object_array)
       91    0.001    0.000    0.309    0.003 construction.py:732(<listcomp>)
     1911    0.005    0.000    0.308    0.000 construction.py:726(convert)
     2366    0.257    0.000    0.265    0.000 generic.py:5132(__setattr__)

```

###Result of profiler for case 2

```bash
    ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    1.479    1.479   12.161   12.161 base_simulation.py:244(simulate)
       91    0.002    0.000    7.149    0.079 runners.py:8(run)
      182    0.002    0.000    7.072    0.039 base_events.py:573(run_until_complete)
      182    0.002    0.000    7.064    0.039 base_events.py:546(run_forever)
      364    0.005    0.000    7.060    0.019 base_events.py:1769(_run_once)
      364    0.001    0.000    7.032    0.019 events.py:79(_run)
      364    0.002    0.000    7.030    0.019 {method 'run' of 'Context' objects}
       91    0.368    0.004    7.025    0.077 summary.py:60(add)
       91    0.001    0.000    5.121    0.056 frame.py:7603(append)
       91    0.001    0.000    5.120    0.056 concat.py:70(concat)
       91    0.008    0.000    2.746    0.030 concat.py:456(get_result)
       91    0.285    0.003    2.725    0.030 concat.py:31(concatenate_block_managers)
       91    0.004    0.000    2.373    0.026 concat.py:295(__init__)
      182    0.001    0.000    2.306    0.013 generic.py:5207(_consolidate)
      182    0.000    0.000    2.305    0.013 generic.py:5199(_consolidate_inplace)
      182    0.001    0.000    2.305    0.013 generic.py:5188(_protect_consolidate)
      182    0.001    0.000    2.303    0.013 generic.py:5202(f)
     1183    0.013    0.000    1.862    0.002 concat.py:306(_concatenate_join_units)
   111748    0.434    0.000    1.838    0.000 simulation.py:26(target_stock)
      182    0.001    0.000    1.811    0.010 managers.py:932(consolidate)
      181    0.001    0.000    1.804    0.010 managers.py:948(_consolidate_inplace)
       90    0.002    0.000    1.792    0.020 managers.py:1856(_consolidate)
      270    1.016    0.004    1.761    0.007 managers.py:1873(_merge_blocks)
5843/5483    1.396    0.000    1.572    0.000 {built-in method numpy.core._multiarray_umath.implement_array_function}
     1710    0.006    0.000    1.383    0.001 <__array_function__ internals>:2(concatenate)
      182    0.004    0.000    1.146    0.006 frame.py:440(__init__)
   239330    0.337    0.000    1.018    0.000 base_simulation.py:85(forecast_lt_rp)
     1183    0.006    0.000    0.912    0.001 concat.py:316(<listcomp>)
     2353    0.020    0.000    0.905    0.000 concat.py:233(get_reindexed_values)
     2353    0.043    0.000    0.864    0.000 algorithms.py:1586(take_nd)
     1349    0.015    0.000    0.810    0.001 concat.py:110(concat_compat)
       91    0.002    0.000    0.782    0.009 construction.py:498(to_arrays)
       91    0.006    0.000    0.780    0.009 construction.py:609(_list_of_dict_to_arrays)
   351078    0.147    0.000    0.767    0.000 simulation.py:13(moving_avg)
      180    0.000    0.000    0.705    0.004 <__array_function__ internals>:2(vstack)
      180    0.001    0.000    0.703    0.004 shape_base.py:223(vstack)
   351078    0.425    0.000    0.619    0.000 base_simulation.py:178(required_units_avg)
     2366    0.498    0.000    0.507    0.000 generic.py:5132(__setattr__)
       91    0.000    0.000    0.492    0.005 construction.py:709(_convert_object_array)
       91    0.001    0.000    0.492    0.005 construction.py:732(<listcomp>)

```
