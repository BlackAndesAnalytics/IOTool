import sys
import time
import numpy as np
import pandas as pd
import abc
from random import shuffle, random, sample, randint, randrange, uniform
from copy import deepcopy
from companies.models import Company,Product
from inventory.models import SimulationSummary,OptimizationResult,OptimizationCombination


class Individual:

    def __init__(self, chromosome): 
        self.chromosome = chromosome[:]  
        self.fitness = -1

    def __eq__(self, other):
        if isinstance(self, other.__class__):
            return self.chromosome == other.chromosome
        return False

    def __hash__(self):
        return hash(tuple(self.chromosome))

    def __iter__(self):
        return iter(self.chromosome)

    def crossover_onepoint(self, other):

        c = int(randrange(len(self.chromosome)))
        ind1 = Individual(np.concatenate((self.chromosome[:c], other.chromosome[c:])))
        ind2 = Individual(np.concatenate((other.chromosome[:c], self.chromosome[c:])))
        return [ind1, ind2]   
    
    def crossover_uniform(self, other):
        chromosome1 = []
        chromosome2 = []

        for i in range(len(self.chromosome)):
            if uniform(0, 1) < 0.5:
                chromosome1.append(self.chromosome[i])
                chromosome2.append(other.chromosome[i])
            else:
                chromosome1.append(other.chromosome[i])
                chromosome2.append(self.chromosome[i])

        ind1 = Individual(chromosome1)
        ind2 = Individual(chromosome2)
        return [ind1, ind2] 

    def mutation_flip(self, size):
        new_chromosome = deepcopy(self.chromosome)
        mutGene = randrange(0,len(new_chromosome))  
        new_chromosome[mutGene] = randint(0, size-1)
        return Individual(new_chromosome)


class Heuristic_e2e:

    def __init__(self, chromosome_size, item_size , itemPool, x_axis, y_axis, fitness):
        self.chromosome_size = chromosome_size
        self.item_size = item_size
        self.itemPool = itemPool
        self.x_axis = x_axis
        self.y_axis = y_axis
        self.fitness = fitness

    def evolve(self):
        aggregatedSlope = self.get_aggregated_slope()
        individualSlope = self.get_individual_slope()
        front = self.get_pareto_front(individualSlope, aggregatedSlope)
        return front

    def get_pareto_front(self,individualSlope, aggregatedSlope):
        population = []
        n_sim = self.item_size
        n_prod = self.chromosome_size


        for j in range(1, n_sim):
            new_chromosome = np.zeros(n_prod, dtype=np.int8)
            for i in range(n_prod):
            
                global_slope = aggregatedSlope[j]
                local_slope = individualSlope[i,j]
                slopeIndex = j

                if local_slope > global_slope:
                    for slopeIndex in range(j, 0, -1):
                        slope = individualSlope[i,slopeIndex]
                        if local_slope < global_slope: break

                elif local_slope < global_slope:
                    for slopeIndex in range(j, len(aggregatedSlope)):
                        slope = individualSlope[i,slopeIndex]
                        if local_slope > global_slope: break

                new_chromosome[i] = slopeIndex
            
            individual = Individual(new_chromosome)
            population.append(individual)
        self.evaluate_population(population)
        return population

    def evaluate_population(self, population):
        for i in range(len(population)):
            if population[i].fitness == -1:   
                population[i].fitness = self.fitness(population[i].chromosome)
    
    def get_individual_slope(self):
        n_sim = self.item_size
        n_prod = self.chromosome_size

        slope = np.zeros((n_prod, n_sim))

        for i in range(n_prod):
            item = self.itemPool[i]
            for j in range(1, n_sim):
                if self.x_axis=="avg_inventory_m3" and self.y_axis=="stockout":
                    delta_x = item.avg_inventory_m3[j] - item.avg_inventory_m3[j-1]
                    delta_y = -(item.stockout[j] - item.stockout[j-1])

                elif self.x_axis=="avg_inventory_m3" and self.y_axis=="fillrate":
                    delta_x = item.avg_inventory_m3[j] - item.avg_inventory_m3[j-1]
                    delta_y = item.fillrate[j] - item.fillrate[j-1]
                
                elif self.x_axis=="avg_inventory_usd" and self.y_axis=="stockout":
                    delta_x = item.avg_inventory_usd[j] - item.avg_inventory_usd[j-1]
                    delta_y = -(item.stockout[j] - item.stockout[j-1])

                elif self.x_axis=="avg_inventory_usd" and self.y_axis=="fillrate":
                    delta_x = item.avg_inventory_usd[j] - item.avg_inventory_usd[j-1]
                    delta_y = item.total_shipments_usd[j] - item.total_shipments_usd[j-1]

                slope[i, j] = delta_x / delta_y if delta_y != 0 else 10**12 

        return slope

    def get_aggregated_slope(self):
        n_sim = self.item_size
        n_prod = self.chromosome_size
        global_slope = np.zeros(n_sim)

        for j in range(1, n_sim):
            global_delta_x, global_delta_y = 0, 0
    
            for i in range(n_prod):
                item = self.itemPool[i]

                if self.x_axis=="avg_inventory_m3" and self.y_axis=="stockout":
                    delta_x = item.avg_inventory_m3[j] - item.avg_inventory_m3[j-1]
                    delta_y = -(item.stockout[j] - item.stockout[j-1])

                elif self.x_axis=="avg_inventory_m3" and self.y_axis=="fillrate":
                    delta_x = item.avg_inventory_m3[j] - item.avg_inventory_m3[j-1]
                    delta_y = item.fillrate[j] - item.fillrate[j-1]
                
                elif self.x_axis=="avg_inventory_usd" and self.y_axis=="stockout":
                    delta_x = item.avg_inventory_usd[j] - item.avg_inventory_usd[j-1]
                    delta_y = -(item.stockout[j] - item.stockout[j-1])

                elif self.x_axis=="avg_inventory_usd" and self.y_axis=="fillrate":
                    delta_x = item.avg_inventory_usd[j] - item.avg_inventory_usd[j-1]
                    delta_y = item.total_shipments_usd[j] - item.total_shipments_usd[j-1]
            
                global_delta_x += delta_x
                global_delta_y += delta_y
                
            global_slope[j] = global_delta_x / global_delta_y if global_delta_y != 0 else 10**12 

        return global_slope
    
    def is_pareto_efficient(self, population):

        costs = np.array([i.fitness for i in population])
        is_efficient = np.arange(costs.shape[0])
        n_points = costs.shape[0]
        next_point_index = 0  # Next index in the is_efficient array to search for
        while next_point_index<len(costs):
            nondominated_point_mask = np.any(costs < costs[next_point_index], axis=1)
            nondominated_point_mask[next_point_index] = True
            is_efficient = is_efficient[nondominated_point_mask]  # Remove dominated points
            costs = costs[nondominated_point_mask]
            next_point_index = np.sum(nondominated_point_mask[:next_point_index])+1

        return [population[i] for i in is_efficient]
    
    
    def get_paretofront_population(self, population):

        population = deepcopy(population)
        pop_size = len(population)
        pareto_front = np.ones(pop_size, dtype=bool)
        
        for i in range(pop_size):
            for j in range(pop_size):
                if all(np.asarray(population[j].fitness) <= np.asarray(population[i].fitness)) and any(np.asarray(population[j].fitness) < np.asarray(population[i].fitness)):
                    pareto_front[i] = 0
                    break  

        paretofront_population = []
        for i in range(pop_size):  
            if pareto_front[i]: paretofront_population.append(population[i])
            
        return paretofront_population

class BaseGeneticAlgorithm:

    def __init__(self, chromosome_size, item_size , fitness):

        self.chromosome_size = chromosome_size
        self.item_size = item_size
        self.fitness = fitness
        self.min_pop_size = 80
        self.max_pop_size = 120
        self.pop_size = 100
        self.generations = 300
        self.p_mut = 0.05
        self.crossover = "uniform"
        self.mutation = "flip"
        

    def evolve(self):
        #Initialize population
        P = self.create_initial_population()
        
        #Iterate for the number of generations
        for g in range(self.generations):   
            if g % 10 == 0: print (f'Generation: {g}/{self.generations}')
            
            #Create children population and evaluate
            Q = self.build_offspring_population(P)
            self.evaluate_population(Q)

            #Extend population
            P.extend(Q)
            P = self.build_next_population(P)

        return self.get_paretofront_population(P)


    def create_initial_population(self):
        population = []
        for i in range(self.pop_size):
            new_chromosome = np.zeros(self.chromosome_size, dtype=np.int8)
            for j in range(self.chromosome_size):
                new_chromosome[j] = randint(0, self.item_size-1)
                individual = Individual(new_chromosome)
            population.append(individual)
        self.evaluate_population(population)
        return population
    

    def evaluate_population(self, population):
        for i in range(len(population)):
            if population[i].fitness == -1:   
                population[i].fitness = self.fitness(population[i].chromosome)


    def build_offspring_population(self, population):     
        
        pop_size = len(population)
        mating_pool = []

        for i in range(int(pop_size/2)): 
            permut = np.random.permutation(pop_size)
            mating_pool.append((population[permut[0]], population[permut[1]])) 

        offspring_population = []
        for i in range(len(mating_pool)): 
            if self.crossover == "onepoint":
                offspring_population.extend(mating_pool[i][0].crossover_onepoint(mating_pool[i][1]))
            elif self.crossover == "uniform":
                offspring_population.extend(mating_pool[i][0].crossover_uniform(mating_pool[i][1]))
            else:
                raise NotImplementedError


        for i in range(len(offspring_population)):
            if uniform(0, 1) < self.p_mut: 
                if self.mutation == "flip":
                    offspring_population[i] = offspring_population[i].mutation_flip(self.item_size) 
                else:
                    raise NotImplementedError

        #TODO: filter children not in population
        return offspring_population

    def build_next_population(self, population):

        population = deepcopy(population)
        next_population = []
        
        while len(next_population) < self.min_pop_size:
            
            paretofront_population = self.get_paretofront_population(population)
            
            # si poblacion actual + paretofront excede el maximo permitido -> reduce paretofront con el metodo de crowding
            combined_population_size = len(next_population) + len(paretofront_population)
            if  combined_population_size > self.max_pop_size:
                paretofront_population = self.select_by_crowding(paretofront_population, self.max_pop_size-len(next_population)) 
            
            # Adiciona la frontera de Pareto (original o reducida) a la poblacion en construccion
            next_population.extend(paretofront_population)
        
            # remueve de population los individuos que fueron agregados a next_population 
            for i in range( len(paretofront_population) ):
                for j in range( len(population) ):
                    if all( np.asarray(paretofront_population[i].chromosome) == np.asarray(population[j].chromosome) ):
                        del(population[j])
                        break
                        
        return next_population

    


    def select_by_crowding(self, population, num_individuals):

        population = deepcopy(population)
        pop_size = len(population)
        
        num_objectives = len(population[0].fitness)
        
        # extrae los fitness de la poblacion en la matriz fitnesses
        fitnesses = np.zeros([pop_size, num_objectives])
        for i in range(pop_size): fitnesses[i,:] = population[i].fitness
            
        # obtiene las  distancias  crowding
        crowding_distances = self.get_crowding_distances(fitnesses)   
        
        population_selected = []   # poblacion escogida

        for i in range(num_individuals):  # por cada individuo a seleccionar

            # escoje dos individuos aleatoriamente de la poblacion no escogida aun
            permut = np.random.permutation(len(population))
            ind1_id = permut[0]
            ind2_id = permut[1]

            # Si ind1_id es el mejor
            if crowding_distances[ind1_id] >= crowding_distances[ind2_id]:

                # traslada el individuo ind1 de population a la lista de individuos seleccionados
                population_selected.append( population.pop(ind1_id) )
                # remueve la distancia crowding del individuo seleccionado
                crowding_distances = np.delete(crowding_distances, ind1_id, axis=0)
                
            else:  # Si ind2_id es el mejor
                
                # traslada el individuo ind2 de population a la lista de individuos seleccionados
                population_selected.append( population.pop(ind2_id) )
                # remueve la distancia crowding del individuo seleccionado
                crowding_distances = np.delete(crowding_distances, ind2_id, axis=0)

        return (population_selected)

    @staticmethod
    def get_crowding_distances(fitnesses):
        
        pop_size = len(fitnesses[:,0])
        num_objectives = len(fitnesses[0,:])
        crowding_matrix = np.zeros((pop_size, num_objectives))
        normalized_fitnesses = (fitnesses - fitnesses.min(0)) / fitnesses.ptp(0)

        for col in range(num_objectives): 
            crowding = np.zeros(pop_size)

            # puntos extremos tienen maximo crowding
            crowding[0] = 1
            crowding[pop_size - 1] = 1

            # ordena los fitness normalizados del objectivo actual
            sorted_fitnesses = np.sort(normalized_fitnesses[:, col])
            sorted_fitnesses_index = np.argsort(normalized_fitnesses[:, col])

            # Calcula la distancia crowding de cada individuo como la diferencia de score de los vecinos
            crowding[1:pop_size - 1] = (sorted_fitnesses[2:pop_size] - sorted_fitnesses[0:pop_size - 2])

            # obtiene el ordenamiento original
            re_sort_order = np.argsort(sorted_fitnesses_index)
            sorted_crowding = crowding[re_sort_order]

            # Salva las distancias crowding para el objetivo que se esta iterando
            crowding_matrix[:, col] = sorted_crowding

        # Obtiene las distancias crowding finales sumando las distancias crowding de cada objetivo 
        crowding_distances = np.sum(crowding_matrix, axis=1)

        return crowding_distances


    @staticmethod
    def get_paretofront_population(population):

        population = deepcopy(population)
        pop_size = len(population)
        pareto_front = np.ones(pop_size, dtype=bool)
        
        for i in range(pop_size):
            for j in range(pop_size):
                if all(np.asarray(population[j].fitness) <= np.asarray(population[i].fitness)) and any(np.asarray(population[j].fitness) < np.asarray(population[i].fitness)):
                    pareto_front[i] = 0
                    break  

        paretofront_population = []
        for i in range(pop_size):  
            if pareto_front[i] == 1: paretofront_population.append(population[i])
            
        return paretofront_population


class SameCover:
    def __init__(self, chromosome_size, item_size, ItemPool, x_axis, y_axis, fitness):
        self.chromosome_size = chromosome_size
        self.item_size = item_size
        self.itemPool = ItemPool
        self.x_axis = x_axis
        self.y_axis = y_axis
        self.fitness = fitness
    
    def evolve(self):
        population = []
        for i in range(self.item_size):
            new_chromosome = np.ones(self.chromosome_size, dtype=np.int8) * i
            individual = Individual(new_chromosome)
            population.append(individual)

        self.evaluate_population(population)
        return population

    def evaluate_population(self, population):
        for i in range(len(population)):
            if population[i].fitness == -1:   
                population[i].fitness = self.fitness(population[i].chromosome)


class TradeOffCurve:
    
    def __init__(self, params):
        self.x_axis = params['x_axis']
        self.y_axis = params['y_axis']
        self.safety_stock = params['safety_stock']
        self.stock_policy = params['stock_policy']
        self.is_fixed_stock = params['is_fixed_stock']
        self.company = Company.objects.get(id=params['company_id'])
        self.products = SimulationSummary.objects.filter(company=self.company).values('product').distinct()
        self.algorithm = params['algorithm'] #NSGA2, e2eHeuristic
        

    def process(self):

        ItemPool = [pd.DataFrame(SimulationSummary.objects.filter(safety_stock=self.safety_stock,
            stock_policy=self.stock_policy, company=self.company, 
            product= f['product']).values('avg_inventory_usd','avg_inventory_m3',
            'stockout','fillrate','total_shipments_usd', 'total_demand_usd')) for f in self.products]

        chromosome_size = len(ItemPool)
        item_size = len(ItemPool[0])
        fitness = self.get_fitness(ItemPool)
        
        if self.algorithm == "NSGA2":
            front = BaseGeneticAlgorithm(chromosome_size, item_size, fitness).evolve()
        elif self.algorithm == "e2eHeuristic":
            front = Heuristic_e2e(chromosome_size, item_size, ItemPool, self.x_axis, 
                self.y_axis, fitness).evolve()
        elif self.algorithm == "same_cover":
            front = SameCover(chromosome_size, item_size, ItemPool, self.x_axis, 
                self.y_axis, fitness).evolve()
        else:
            raise Exception("Not Implemented Method")
        
        self.save_results(front)
        
    
    def save_results(self, front):

        #Delete previous Optimization Result
        OptimizationResult.objects.filter(company=self.company, x_axis= self.x_axis, y_axis= self.y_axis,
            safety_stock= self.safety_stock, stock_policy=self.stock_policy, classification = self.algorithm).delete()

        #Save OptimizationResult
        for i, front_point in enumerate(front):
            opt_result = OptimizationResult(company= self.company, classification = self.algorithm,
            x_axis = self.x_axis, y_axis = self.y_axis, safety_stock= self.safety_stock,
            stock_policy= self.stock_policy, x_value = front_point.fitness[0],
            y_value = front_point.fitness[1])
            opt_result.save()

            list_optProd = [None] * len(self.products)
            for j , prod in enumerate(self.products):
                product = Product.objects.get(id=prod['product'])
                temp = OptimizationCombination(opt_result = opt_result,
                product = product, sim_index = front_point.chromosome[j] + 1)
                list_optProd[j] = temp
            
            OptimizationCombination.objects.bulk_create(list_optProd)

    def get_fitness(self,ItemPool):
        options_x_axis = ['avg_inventory_usd','avg_inventory_m3']
        options_y_axis = ['stockout','fillrate']

        if not (self.x_axis in (options_x_axis) or self.y_axis in (options_y_axis)):
            raise NotImplementedError

        if self.x_axis=="avg_inventory_m3" and self.y_axis=="stockout":
            return lambda x: [self.avg_inventory_m3(x, ItemPool), self.stockout(x, ItemPool)]

        elif self.x_axis=="avg_inventory_m3" and self.y_axis=="fillrate":
            return lambda x: [self.avg_inventory_m3(x, ItemPool), self.lost_margin(x, ItemPool)]
        
        elif self.x_axis=="avg_inventory_usd" and self.y_axis=="stockout":
            return lambda x: [self.avg_inventory_usd(x, ItemPool), self.stockout(x, ItemPool)]

        elif self.x_axis=="avg_inventory_usd" and self.y_axis=="fillrate":
            return lambda x: [self.avg_inventory_usd(x, ItemPool), self.lost_margin(x, ItemPool)]

    @staticmethod
    def avg_inventory_usd(individual,ItemPool):
        avg_inventory = 0
        for i, item in enumerate(ItemPool):
            index = individual[i]
            avg_inventory += item.avg_inventory_usd[index]
        return avg_inventory

    @staticmethod
    def avg_inventory_m3(individual,ItemPool):
        avg_inventory_m3 = 0
        for i, item in enumerate(ItemPool):
            index = individual[i]
            avg_inventory_m3 += item.avg_inventory_m3[index]
        return avg_inventory_m3

    @staticmethod
    def stockout(individual, ItemPool):
        stockout = 0
        for i, item in enumerate(ItemPool):
            index = individual[i]
            stockout += item.stockout[index]
        return stockout/len(ItemPool)
    
    @staticmethod
    def lost_margin(individual, ItemPool):
        total_shipments , total_demand = 0, 0 
        for i, item in enumerate(ItemPool):
            index = individual[i]
            total_shipments += item.total_shipments_usd[index]
            total_demand += item.total_demand_usd[index]
        return 1 - total_shipments/total_demand
