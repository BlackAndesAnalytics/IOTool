# -*- coding: utf-8 -*-
"""
Created on Tue Mar 23 16:32:57 2021
@author: Eduardo Cuya
@company: Black Andes Analytics
@email: eduardo.cuya@pucp.edu.pe
"""
import sys
import time
import numpy as np
from random import shuffle, random, sample, randint, randrange, uniform
from copy import deepcopy
import matplotlib.pyplot as plt
import os
import pandas as pd
from pareto import *


base_population = []
for i in range(NUM_ITEMS):
    new_chromosome = np.zeros(chromosome_size,dtype=np.int8)
    for j in range(chromosome_size):
        new_chromosome[j] = i  
    population.append( Individual(new_chromosome) )
        
        
#pool de items a optimizar
path = os.path.abspath("C:/Users/Christian/Desktop/IOTool/inventory_simulation-master/NSNGA-II/data")
files = os.listdir(path)

ItemPool = [None] * len(files)
for i,f in enumerate(files):
    data = pd.read_csv(os.path.join(path,f))
    ItemPool[i] = Item(data['avg_inventory'],data['avg_stockout'],data['total_shipments'])



## Hiperparametros del algoritmo genetico
NUM_ITEMS = len(ItemPool)

#POP_SIZE = 50
MIN_POP_SIZE = 100
MAX_POP_SIZE = 100
RANGE_SIZE = 29
CHROMOSOME_SIZE = NUM_ITEMS
GENERATIONS = 300   # numero de generaciones
PMUT = 0.1         # tasa de mutacion



P = init_population( MAX_POP_SIZE, CHROMOSOME_SIZE, RANGE_SIZE)   # Crea  una poblacion inicial

#  evalua la poblacion inicial
evaluate_population(P, ItemPool)


## CODIGO PRINCIPAL DEL  ALGORITMO GENETICO  NSGA-II

## Ejecuta los ciclos evolutivos 
for g in range(GENERATIONS):   # Por cada generacion
    
    if g %10 == 0:
        print ('Generacion {} (de {}) '.format(g, GENERATIONS))
    
    ## genera y evalua la poblacion hija    
    Q = build_offspring_population(P, "uniform", "flip", PMUT)
    evaluate_population(Q, ItemPool)
    
    ## une la poblacion padre y la poblacion hija
    P.extend(Q) 
    
    ## Construye la poblacion de la siguiente generacion
    P = build_next_population(P, MIN_POP_SIZE, MAX_POP_SIZE)

# Obtiene la poblacion de la frontera de pareto final 
pareto_front_population = get_paretofront_population(P)


## Plotea los individuos de la frontera de Pareto final
pop_size = len(pareto_front_population)
num_objectives = len(pareto_front_population[0].fitness)
    
# extrae los fitness de la poblacion en la matriz fitnesses
fitnesses = np.zeros([pop_size, num_objectives])
for i in range(pop_size): fitnesses[i,:] = pareto_front_population[i].fitness

x = fitnesses[:, 0]
y = fitnesses[:, 1]

plt.xlabel('Avg Inventory')
plt.ylabel('Stockout (%)')
plt.scatter(x,y)

#plt.savefig('pareto.png')
plt.legend()
plt.show()


#Baseline
# base_population = []
# for i in range(1,RANGE_SIZE):
#     new_chromosome = np.zeros(CHROMOSOME_SIZE, dtype=np.int8)
#     for j in range(CHROMOSOME_SIZE):
#         new_chromosome[j] = i  
#     base_population.append( Individual(new_chromosome) )

base_population = [Individual(np.array([15]*5, dtype=np.int8))]

evaluate_population(base_population, ItemPool)
pop_size = len(base_population)
num_objectives = len(base_population[0].fitness)
    
# extrae los fitness de la poblacion en la matriz fitnesses
fitnesses_base = np.zeros([pop_size, num_objectives])
for i in range(pop_size): fitnesses_base[i,:] = base_population[i].fitness

x_base = fitnesses_base[:, 0]
y_base = fitnesses_base[:, 1]

x = fitnesses[:, 0]
y = fitnesses[:, 1] 

plt.xlabel('Avg Inventory ($)')
plt.ylabel('Stockout (%)')
plt.scatter(x,y)
plt.scatter(x_base,y_base, color="green")
#plt.savefig('pareto.png')
plt.legend(['Optimized', 'Current'])
plt.show()


#Analyze results

for i in range(5):
  b = pareto_front_population[i].fitness
  print(b)
  
for i in range(5):
  a = pareto_front_population[i].chromosome
  print(a)
  
  