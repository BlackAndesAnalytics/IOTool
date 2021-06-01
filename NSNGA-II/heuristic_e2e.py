# -*- coding: utf-8 -*-
"""
Created on Wed Mar 24 10:38:35 2021

@author: Christian
"""

import numpy as np

RANGE_SIZE = 30
POOL_SIZE = 5

global_avg_inventory = np.zeros(RANGE_SIZE)
global_total_shipment = np.zeros(RANGE_SIZE)
global_total_shipment_x_rupture = np.zeros(RANGE_SIZE)

for i in ItemPool:
    global_avg_inventory += i.avg_inventory
    global_total_shipment += i.on_time_shipment
    global_total_shipment_x_rupture +=  i.on_time_shipment * i.rupture

global_rupture = global_total_shipment_x_rupture/global_total_shipment


global_slope = []
for i in range(2,len(global_rupture)):
    slope = -(global_avg_inventory[i]-global_avg_inventory[i-1])/(global_rupture[i]-global_rupture[i-1])
    global_slope.append(slope)
    

e2e_Pool = np.zeros((len(global_slope),POOL_SIZE))

for i, Pool in enumerate(ItemPool):
    local_slope = []
    avg_inventory = Pool.avg_inventory
    rupture = Pool.rupture
    for j in range(2,RANGE_SIZE):
        if rupture[j]-rupture[j-1] != 0:
            slope = -(avg_inventory[j]-avg_inventory[j-1])/(rupture[j]-rupture[j-1])
        else:
            slope = -(avg_inventory[j]-avg_inventory[j-2])/(rupture[j]-rupture[j-2])
            
        local_slope.append(slope) 
    
    local_slope = np.array(local_slope)
    for k in range(len(global_slope)):
        e2e_Pool[k,i] = np.argmin(abs(local_slope - global_slope[k]))
        
        


e2e_population = [Individual([int(item) for item in i]) for i in e2e_Pool]
e2e_population = get_paretofront_population(e2e_population)

pop_size = len(e2e_population)
num_objectives = len(e2e_population[0].fitness)
    
# extrae los fitness de la poblacion en la matriz fitnesses
fitnesses_e2e = np.zeros([pop_size, num_objectives])
for i in range(pop_size): fitnesses_e2e[i,:] = e2e_population[i].fitness

x_e2e = fitnesses_e2e[:, 0]
y_e2e = fitnesses_e2e[:, 1]

plt.xlabel('Avg Inventory ($)')
plt.ylabel('Stockout (%)')
plt.scatter(x,y, color="black")
plt.scatter(x_e2e,y_e2e, color="blue")
plt.scatter(x_base,y_base, color="green")
#plt.savefig('pareto.png')
plt.legend(['BlackAndes','E2E','Current'])
plt.show()

