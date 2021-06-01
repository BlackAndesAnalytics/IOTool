import dash
from dash.dependencies import Input, Output, State
import dash_core_components as dcc
import dash_html_components as html
import dash_table

import urllib.parse

import numpy as np
import pandas as pd

from numba import jit

from time import time

import webbrowser
from threading import Timer

from params import *   # Loading parameters from params.py file

### CONSTANTS - START ###

min_backorder_value = 10**-2 if backorder_metric_in_days else 10**-4

max_beta_1_value = -10**-6

min_alternative_forecast = 10**-6

backorder_metric_multiplier = 1 if backorder_metric_in_days else 100

### CONSTANTES - END ###


### GUI TEXT - START ###

if not translate_to_portuguese:
    # Titles
    item_view_text = 'Item View'
    group_view_text = 'Group: '
    whole_view_text = 'Whole View'
    tradeoff_analysis_text = 'Trade-off Analysis'
    inventory_simulation_text = 'Inventory Simulation'
    sku_drilldown_text = 'SKU Drill Down'

    # SKU ID
    sku_id_text = 'SKU ID'

    # Units
    days_text = 'days'
    day_text = 'day'
    backorder_metric_unit_text_1 = days_text if backorder_metric_in_days else '%'
    backorder_metric_unit_text_2 = (' ' + days_text) if backorder_metric_in_days else '%'

    # Backorder
    backorder_text_base = 'Stockout' if lost_sale_bool else 'Backorder'
    backorder_text_1 =  '{} ({})'.format(backorder_text_base, backorder_metric_unit_text_1)
    backorder_text_2 = '- '+backorder_text_base+': '
    combined_backorder_text = '- Combined '+backorder_text_base+': '
    approx_backorder_text = 'Approx. {} ({})'.format(backorder_text_base, backorder_metric_unit_text_1)
    real_backorder_text = 'Real {} ({})'.format(backorder_text_base, backorder_metric_unit_text_1)
    delta_backorder_text = '{} Difference ({})'.format(backorder_text_base, backorder_metric_unit_text_1)

    # Avg Inventory Investment
    avg_inventory_investment_text_1 = 'Avg Inventory Investment ($)'
    avg_inventory_investment_text_2 = '- Avg Inventory Investment: $'
    combined_inventory_investment_text = '- Combined Avg Inventory Investment: $'
    approx_inventory_investment_text = 'Approx. Avg Inventory Investment ($)'
    real_inventory_investment_text = 'Real Avg Inventory Investment ($)'
    delta_inventory_investment_text = 'Inventory Investment Difference ($)'

    # Trade-off curves labels
    simulations_label_text = 'Simulations'
    fit_label_text = 'Fit'
    real_label_text = 'Real'
    simulations_alt_label_text = 'Sim. (Alt Fcst)'
    fit_alt_label_text = 'Fit (Alt Fcst)'
    agg_fit_label_text = 'Agg. Fit'
    new_fit_label_text = 'New Fit'
    agg_fit_alt_label_text = 'Agg. Fit (Alt Fcst)'
    new_fit_alt_label_text = 'New Fit (Alt Fcst)'

    # Min-Max
    min_text = 'Min' + (' ('+days_text+')' if min_max_in_days else ' (un.)')
    max_text = 'Max' + (' ('+days_text+')' if min_max_in_days else ' (un.)')
    min_un_text = 'Min (un.)'
    max_un_text = 'Max (un.)'

    # Simulation graph labels
    ioh_eod_label_text = 'Inventory OH EOD'
    backorder_eod_label_text = backorder_text_base if lost_sale_bool else backorder_text_base+' EOD'
    demand_label_text = 'Demand'
    shipments_label_text = 'Shipments'
    orders_label_text = 'Orders'
    inventory_history_label_text = 'Inventory Hist'
    backorder_history_label_text = 'Backorder Hist' if backorder_as_input else 'Sales Hist'
    ioo_eod_label_text = 'Inventory OO EOD'
    ip_eod_label_text = 'Inventory Position EOD'
    forecast_label_text = 'Forecast'

    # Buttons
    download_graph_data_text = 'Download Graph Data'
    calculate_text = 'Calculate'
    download_policy_text = 'Download Policy'
    download_orders_text = 'Download Orders'
    download_results_text = 'Download Results'

    # Others
    simulation_results_text = '**Simulation Results:**'
    real_performance_text = '**Real Performance:**'
    eom_text = 'EOM'
    product_attributes_text = '**Product Attributes:**'
    lead_time_text = '- Lead Time: '
    unit_cost_text = '- Unit Cost: $'
    max_investment_ratio_text = 'Max Investment Ratio ($/$)'
    max_combined_inventory_text = '- Max Combined Inventory:'
    max_combined_inventory_units_text = 'pallets' if units_per_pallet_as_input else 'un.'
    combined_avg_ioo_text = '- Combined Avg IOO: $'
    avg_ioo_text = 'Avg IOO ($)'
    bo_eom_text = 'BO EOM (%)'
    real_bo_eom_text = 'Real BO EOM (%)'
    demand_value_text = 'Demand Value ($)'
    demand_periods_text = 'Periods w/ Demand'
    evaluation_periods_text = 'Evaluation Periods'
    curves_distance_text = 'Curves Dist.'

    # App name
    app_name_text = 'Min-Max Simulation'

    # Start tab
    start_tab_text = 'Start'
    data_processing_text = 'Data Processing'
    simulation_text = 'Simulation'
    process_data_text = 'Process Data'
    run_simulation_text = 'Run Simulation'
    # days_of_stock_increments_text = 'Days of stock increments'
    # lead_time_multiplier_text = 'Lead time multiplier'
    # use_new_backorder_metric_text = 'Use new backorder metric'

else:
    # Titles
    item_view_text = 'Visão por Item'
    group_view_text = 'Grupo: '
    whole_view_text = 'Visão Agregada'
    tradeoff_analysis_text = 'Análise de Trade-off'
    inventory_simulation_text = 'Simulação de Estoque'
    sku_drilldown_text = 'Detalhamento por SKU'

    # SKU ID
    sku_id_text = 'SKU'

    # Units
    days_text = 'dias'
    day_text = 'dia'
    backorder_metric_unit_text_1 = days_text if backorder_metric_in_days else '%'
    backorder_metric_unit_text_2 = (' ' + days_text) if backorder_metric_in_days else '%'

    # Backorder
    backorder_text_base = 'Stockout' if lost_sale_bool else 'Backorder'
    backorder_text_1 = '{} ({})'.format(backorder_text_base, backorder_metric_unit_text_1)
    backorder_text_2 = '- '+backorder_text_base+': '
    combined_backorder_text = '- '+backorder_text_base+' Agregado: '
    approx_backorder_text = '{} Aproximado ({})'.format(backorder_text_base, backorder_metric_unit_text_1)
    real_backorder_text = '{} Real ({})'.format(backorder_text_base, backorder_metric_unit_text_1)
    delta_backorder_text = 'Diferença de {} ({})'.format(backorder_text_base, backorder_metric_unit_text_1)

    # Avg Inventory Investment
    avg_inventory_investment_text_1 = 'Estoque Médio (R$)'
    avg_inventory_investment_text_2 = '- Estoque Médio: R$'
    combined_inventory_investment_text = '- Estoque Agregado Médio: R$'
    approx_inventory_investment_text = 'Estoque Médio Aproximado (R$)'
    real_inventory_investment_text = 'Estoque Médio Real (R$)'
    delta_inventory_investment_text = 'Diferença de Estoque (R$)'

    # Trade-off curves labels
    simulations_label_text = 'Simulações'
    fit_label_text = 'Fit'
    real_label_text = 'Real'
    simulations_alt_label_text = 'Sim. (Fcst Alt.)'
    fit_alt_label_text = 'Fit (Fcst Alt.)'
    agg_fit_label_text = 'Fit Agg.'
    new_fit_label_text = 'Novo Fit'
    agg_fit_alt_label_text = 'Fit Agg. (Fcst Alt.)'
    new_fit_alt_label_text = 'Novo Fit (Fcst Alt.)'

    # Min-Max
    min_text = 'Min' + (' ('+days_text+')' if min_max_in_days else ' (un.)')
    max_text = 'Max' + (' ('+days_text+')' if min_max_in_days else ' (un.)')
    min_un_text = 'Min (un.)'
    max_un_text = 'Max (un.)'

    # Simulation graph labels
    ioh_eod_label_text = 'Estoque OH EOD'
    backorder_eod_label_text = backorder_text_base if lost_sale_bool else backorder_text_base+' EOD'
    demand_label_text = 'Demanda'
    shipments_label_text = 'Envios'
    orders_label_text = 'Ordens'
    inventory_history_label_text = 'Estoque Hist.'
    backorder_history_label_text = 'Backorder Hist.' if backorder_as_input else 'Vendas Hist.'
    ioo_eod_label_text = 'Estoque OO EOD'
    ip_eod_label_text = 'Posição de Estoque EOD'
    forecast_label_text = 'Previsão'

    # Buttons
    download_graph_data_text = 'Exportar Dados do Gráfico'
    calculate_text = 'Calcular'
    download_policy_text = 'Exportar Políticas'
    download_orders_text = 'Exportar Ordens'
    download_results_text = 'Exportar Resultados'

    # Others
    simulation_results_text = '**Resultados da Simulação:**'
    real_performance_text = '**Desempenho Real:**'
    eom_text = 'EOM'
    product_attributes_text = '**Atributos do SKU:**'
    lead_time_text = '- Lead Time: '
    unit_cost_text = '- Custo Unitário: R$'
    max_investment_ratio_text = 'Taxa de Investimento (R$/R$)'
    max_combined_inventory_text = '- Estoque Agregado Máximo:'
    max_combined_inventory_units_text = 'paletes' if units_per_pallet_as_input else 'un.'
    combined_avg_ioo_text = '- Estoque OO Agregado Médio: R$'
    avg_ioo_text = 'Estoque OO Médio (R$)'
    bo_eom_text = 'Backorder EOM (%)'
    real_bo_eom_text = 'Backorder EOM Real (%)'
    demand_value_text = 'Demanda (R$)'
    demand_periods_text = 'Períodos com Demanda'
    evaluation_periods_text = 'Períodos de Avaliação'
    curves_distance_text = 'Dist. das Curvas'

    # App name
    app_name_text = 'Simulador de Políticas de Estoque'

    # Start tab
    start_tab_text = 'Início'
    data_processing_text = 'Processamento de Dados'
    simulation_text = 'Simulação'
    process_data_text = 'Processar Dados'
    run_simulation_text = 'Executar Simulação'
    # days_of_stock_increments_text = 'Days of stock increments'
    # lead_time_multiplier_text = 'Lead time multiplier'
    # use_new_backorder_metric_text = 'Use new backorder metric'

### GUI TEXT - END ###


### CREATING THE SKU GROUP LIST - START ###

try:
    prod_data = pd.read_csv(data_path+'prod_data.csv', sep='|', dtype={
        'SKU_ID': object,
        'LEAD_TIME_DAYS': int,
        'UNIT_COST': float,
        'PRICE': float,
        'REPLENISHMENT_PERIOD': int,
        'MINIMUM_LOT': float,
        'MAX_DAYS_OF_INVENTORY' : float,
        'MULT_LOT': float,
        'PREMIUM_SKU': bool,
        'IOO_UNIT_COST': float,
        'UNITS_PER_PALLET': int,
        'GROUP': str
    })
except:
    group_as_input = False

group_list = prod_data.GROUP.unique().tolist() if group_as_input else []

### CREATING THE SKU GROUP LIST - END ###


### FUNCTIONS - START ###

# Simulation function
@jit(nopython=True)
def min_max_simulation(min_inventory, max_inventory, demand, lead_time, forecast, alternative_forecast, minimum_lot, multiple_lot, days_of_stock_increments, review_period, lead_time_multiplier):
    
    # Adjusting lead time for sensitivity analysis
    lead_time = int(np.ceil(lead_time*lead_time_multiplier))

    num_days = demand.shape[0]
    
    avg_demand = demand.mean()

    if forecast_as_input:
        daily_forecast = forecast[0]
    else:
        daily_forecast = avg_demand

    # Initializing arrays
    inventory_bod = np.zeros(num_days)
    inventory_eod = np.zeros(num_days)

    in_transit_bod = np.zeros(num_days)
    in_transit_eod = np.zeros(num_days)

    backorder_bod = np.zeros(num_days)
    backorder_eod = np.zeros(num_days)
    backorder_new = np.zeros(num_days)

    orders = np.zeros(num_days)
    receipts = np.zeros(num_days)
    shipments = np.zeros(num_days)

    # Initial inventory
    if min_max_in_days:
        # Additive forecast
        if additive_forecast:
            if min_inventory > num_days:
                inventory_bod[0] = forecast.sum() * min_inventory/num_days
            else:
                min_inventory_int = int(min_inventory)
                inventory_bod[0] = forecast[:min_inventory_int].sum()
                if min_inventory > min_inventory_int:
                    inventory_bod[0] += forecast[min_inventory_int] * (min_inventory - min_inventory_int)
        # Multiplicative forecast or average demand
        else:
            inventory_bod[0] = min_inventory*daily_forecast   #Ac
            #inventory_bod[0] = daily_forecast*(min_inventory+max_inventory)/2   #Ab?
    else:
        inventory_bod[0] = (min_inventory+max_inventory)/2   
    if integer_demand:
        inventory_bod[0] = round(inventory_bod[0])

    # Simulating all dates for a given SKU
    for date in range(num_days):
        
        adjusted_min_inventory = min_inventory
        adjusted_max_inventory = max_inventory

        if forecast_as_input:
            daily_forecast = forecast[date]

            if adjust_high_forecasts:
                alternative_daily_forecast = alternative_forecast[date]
                if alternative_daily_forecast > min_alternative_forecast:
                    forecast_ratio = daily_forecast / alternative_daily_forecast
                    if forecast_ratio > forecast_ratio_threshold:
                        adjusted_min_inventory = custom_ceil(adjusted_min_inventory / forecast_ratio, days_of_stock_increments)
                        adjusted_max_inventory = custom_ceil(adjusted_max_inventory / forecast_ratio, days_of_stock_increments)   # Keep the RP difference ???

        else:
            daily_forecast = avg_demand

        if date > 0:
            inventory_bod[date] = inventory_eod[date-1]
            in_transit_bod[date] = in_transit_eod[date-1]
            if not lost_sale_bool:
                backorder_bod[date] = backorder_eod[date-1]

        if min_max_in_days:
            # Additive forecast
            if additive_forecast:
                adjusted_min_inventory_int = int(adjusted_min_inventory)
                adjusted_max_inventory_int = int(adjusted_max_inventory)
                # Min inventory
                if date + adjusted_min_inventory > num_days:
                    min_inventory_units = forecast[date:].sum() * adjusted_min_inventory/forecast[date:].shape[0]
                else:
                    min_inventory_units = forecast[date:date+adjusted_min_inventory_int].sum()
                    if adjusted_min_inventory > adjusted_min_inventory_int:
                        min_inventory_units += forecast[date+adjusted_min_inventory_int] * (adjusted_min_inventory - adjusted_min_inventory_int)
                # Max inventory
                if date + adjusted_max_inventory > num_days:
                    max_inventory_units = forecast[date:].sum() * adjusted_max_inventory/forecast[date:].shape[0]
                else:
                    max_inventory_units = forecast[date:date+adjusted_max_inventory_int].sum()
                    if adjusted_max_inventory > adjusted_max_inventory_int:
                        max_inventory_units += forecast[date+adjusted_max_inventory_int] * (adjusted_max_inventory - adjusted_max_inventory_int)
            # Multiplicative forecast or average demand
            else:
                min_inventory_units = adjusted_min_inventory*daily_forecast
                max_inventory_units = adjusted_max_inventory*daily_forecast
            if integer_demand:
                min_inventory_units = np.ceil(min_inventory_units)
                max_inventory_units = np.ceil(max_inventory_units)
        else:
            min_inventory_units = adjusted_min_inventory
            max_inventory_units = adjusted_max_inventory

        # Min-max replenishment
        if date % review_period == 0:
            inventory_position = inventory_bod[date] + in_transit_bod[date] - backorder_bod[date]
            if inventory_position < min_inventory_units:
                if multiple_lot > 0:
                    orders[date] = np.ceil(max(max_inventory_units - inventory_position, minimum_lot)/multiple_lot)*multiple_lot
                else:
                    orders[date] = max(max_inventory_units - inventory_position, minimum_lot)
        
        if date >= lead_time:
            receipts[date] = orders[date-lead_time]

        shipments[date] = min(demand[date]+backorder_bod[date], inventory_bod[date]+receipts[date])

        inventory_eod[date] = inventory_bod[date] + receipts[date] - shipments[date]

        in_transit_eod[date] = in_transit_bod[date] + orders[date] - receipts[date]

        backorder_eod[date] = backorder_bod[date] + demand[date] - shipments[date]

        backorder_new[date] = min(demand[date], backorder_eod[date])
        
    fixed_additional_inventory = demand[-periods_for_agg_metrics:].mean() * fixed_days_of_stock   # e.g. inventory waiting for shipment
    
    inventory_bod += fixed_additional_inventory
        
    inventory_eod += fixed_additional_inventory
    
    return (
        inventory_bod,
        inventory_eod,
        in_transit_bod,
        in_transit_eod,
        backorder_bod,
        backorder_eod,
        backorder_new,
        orders,
        receipts,
        shipments
    )

# Min-max list creation function
@jit(nopython=True)
def create_min_max_list(demand, replenishment_period_target, lead_time, days_of_stock_increments, review_period):

    avg_demand = demand.mean()
    min_days_of_stock = 0 if allow_min_zero else review_period + lead_time

    if min_max_in_days:
        inf = min_days_of_stock
        sup = max_days_of_stock
        delta = days_of_stock_increments
        spread = replenishment_period_target
    elif integer_demand:
        inf = np.ceil(avg_demand * min_days_of_stock)
        sup = np.ceil(avg_demand * max_days_of_stock)
        delta = np.ceil(avg_demand * days_of_stock_increments)
        spread = np.ceil(avg_demand * replenishment_period_target)
    else:
        inf = avg_demand * min_days_of_stock
        sup = avg_demand * max_days_of_stock
        delta = avg_demand * days_of_stock_increments
        spread = avg_demand * replenishment_period_target

    min_values = np.arange(inf, sup-spread+delta, delta)
    max_values = min_values + spread

    min_max_list = np.concatenate((min_values.reshape(-1,1), max_values.reshape(-1,1)), axis=1)
    
    return min_max_list

# Curve fit - Log model (Log-log commented)
@jit(nopython=True)
def curve_fit_log_model(x, y):
    # Y matrix
    ln_y = np.log(y)
    Y = ln_y.reshape(-1, 1)

    # X matrix
    Ones = np.ones((x.shape[0],1))
    x_columns = x.reshape(-1, 1)
    X = np.concatenate((Ones, x_columns), axis=1)

    # Using transformation to continuos array for a better performance of numba
    X_Prod_Inv = np.ascontiguousarray(np.linalg.inv(X.T@X))

    # Beta's matrix
    betas = X_Prod_Inv@X.T@Y

    beta_0 = betas[0,0]
    beta_1 = betas[1,0]

    x_fit = np.linspace(min(x), max(x), 1000)
    y_fit = np.exp(beta_0 + x_fit*beta_1)

    curve_fit = np.concatenate((x_fit.reshape(-1,1), y_fit.reshape(-1,1)), axis=1)

    return curve_fit, beta_0, beta_1

# Trade-off curve calculations
def tradeoff_curve_calcs(min_max_list, demand, lead_time, unit_cost, inventory_history, sales_history, backorder_history, forecast, alternative_forecast, minimum_lot, multiple_lot, review_period, periods_for_agg_metrics, lead_time_multiplier):

    num_sim = min_max_list.shape[0]
    avg_inventory_results = np.empty(num_sim)
    avg_inventory_results[:] = np.nan
    backorder_results = np.empty(num_sim)
    backorder_results[:] = np.nan

    for sim_index in range(num_sim):
        
        # Min-max params
        min_inventory = min_max_list[sim_index,0]
        max_inventory = min_max_list[sim_index,1]
        
        # Simulation
        inventory_bod, inventory_eod, in_transit_bod, in_transit_eod, backorder_bod, backorder_eod, backorder_new, orders, receipts, shipments = min_max_simulation(
            min_inventory, max_inventory, demand, lead_time, forecast, alternative_forecast, minimum_lot, multiple_lot, days_of_stock_increments, review_period, lead_time_multiplier
        )
            
        # Results
        avg_inventory_results[sim_index] = inventory_eod[-periods_for_agg_metrics:].mean()
        if lost_sale_bool or not use_new_backorder_metric:
            backorder_results[sim_index] = backorder_eod[-periods_for_agg_metrics:].sum() / demand[-periods_for_agg_metrics:].sum()
        else:
            backorder_results[sim_index] = (backorder_eod[-periods_for_agg_metrics:]>0).sum() / backorder_eod[-periods_for_agg_metrics:].shape[0]

        # Stop simulating when reaching backorder close to 0 (and have at least 2 points)
        stop_condition_1 = backorder_results[sim_index] < min_backorder_value
        stop_condition_2 = (np.unique(np.around(avg_inventory_results[:sim_index+1], decimals=2)).shape[0] > 1)
        if stop_condition_1 and stop_condition_2:
            break

    # Removing points where avg_inventory is NaN and setting the zero backorder values to the minimum backorder value
    filter_index = ~np.isnan(avg_inventory_results)
    avg_inventory_results = avg_inventory_results[filter_index]
    backorder_results = backorder_results[filter_index]
    new_min_max_list = min_max_list[filter_index]
    backorder_results[backorder_results < min_backorder_value] = min_backorder_value

    avg_inventory_investment = avg_inventory_results * unit_cost
    points = np.concatenate((avg_inventory_investment.reshape(-1,1), backorder_results.reshape(-1,1)), axis=1)

    # Curve fit - Log model
    curve_fit, beta_0, beta_1 = curve_fit_log_model(avg_inventory_investment, backorder_results)

    # Real point (using history)
    real_avg_inventory_investment = inventory_history[-periods_for_agg_metrics:].mean() * unit_cost
    
    if lost_sale_bool:
        real_backorder_result = 1 - sales_history[-periods_for_agg_metrics:].sum() / demand[-periods_for_agg_metrics:].sum()
    else:
        if backorder_as_input:
            real_backorder_eod = backorder_history
        else:
            real_backorder_eod = demand.cumsum() - sales_history.cumsum()   # + initial backorder ???
        if use_new_backorder_metric:
            real_backorder_result = (real_backorder_eod[-periods_for_agg_metrics:]>0).sum() / real_backorder_eod[-periods_for_agg_metrics:].shape[0]
        else:
            real_backorder_result = real_backorder_eod[-periods_for_agg_metrics:].sum() / demand[-periods_for_agg_metrics:].sum()
    
    real_point = np.array([real_avg_inventory_investment, real_backorder_result], ndmin=2)

    return {
        'points': points,
        'curve_fit': curve_fit,
        'new_min_max_list': new_min_max_list,
        'beta_0': beta_0,
        'beta_1': beta_1,
        'real_point': real_point
    }

# Whole view trade-off analysis calculations - Log model (log-log not implemented)
def whole_view_tradeoff_calcs(total_demand_values, beta_0_values, beta_1_values, derivative, num_dates_values, max_num_dates):

    num_skus = total_demand_values.shape[0]

    avg_inventory_investment_values = np.zeros(num_skus)
    backorder_values = np.zeros(num_skus)

    for i in range(num_skus):

        if total_demand_values[i] > 0:
            y = derivative / (total_demand_values[i] * beta_1_values[i])
        else:
            y = derivative / beta_1_values[i]

        x = (np.log(y) - beta_0_values[i]) / beta_1_values[i]

        avg_inventory_investment_values[i] = max(x,0)
        backorder_values[i] = y if allow_backorder_above_1 else min(y,1)
    
    # Simulation Aggregated Results
    combined_avg_inventory_investment = (avg_inventory_investment_values*num_dates_values).sum() / max_num_dates
    combined_backorder = (backorder_values*total_demand_values).sum() / total_demand_values.sum()

    return {
        'combined_avg_inventory_investment': combined_avg_inventory_investment,
        'combined_backorder': combined_backorder,
        'avg_inventory_investment_values': avg_inventory_investment_values,
        'backorder_values': backorder_values
    }

# Min-max values interpolation to match the backorder target (used in the whole view tab)
def min_max_interpolation(tradeoff_results_list, backorder_values, premium_sku_values, days_of_stock_increments, backorder_target_values):
    
    num_skus = backorder_values.shape[0]
    min_policy_values = np.zeros(num_skus)
    max_policy_values = np.zeros(num_skus)

    for i in range(num_skus):
        
        tradeoff_results = np.array(tradeoff_results_list[i])

        # Backorder target
        if use_fixed_backorder_target:
            bt = backorder_target_values[i]
        else:
            bt = backorder_values[i]

        min_stock_allowed = tradeoff_results[0,0]   # Review period + Lead time (first min of min_max_list)

        if (tradeoff_results[:,3] < bt).sum() == 0:   # Use the two smallest backorders
            
            m1 = tradeoff_results[-2,0]   # min value 1
            b1 = tradeoff_results[-2,3]   # backorder value 1
            m2 = tradeoff_results[-1,0]   # min value 2
            b2 = tradeoff_results[-1,3]   # backorder value 2

        elif (tradeoff_results[:,3] > bt).sum() == 0:   # Use the two largest backorders

            m1 = tradeoff_results[0,0]   # min value 1
            b1 = tradeoff_results[0,3]   # backorder value 1
            m2 = tradeoff_results[1,0]   # min value 2
            b2 = tradeoff_results[1,3]   # backorder value 2

        else:   # Use one backorder below the target and one above

            m1 = tradeoff_results[tradeoff_results[:,3] > bt][-1,0]   # min value 1
            b1 = tradeoff_results[tradeoff_results[:,3] > bt][-1,3]   # backorder value 1
            m2 = tradeoff_results[tradeoff_results[:,3] < bt][0,0]   # min value 2
            b2 = tradeoff_results[tradeoff_results[:,3] < bt][0,3]   # backorder value 2

        # Preventing infinite min values | Exception: higher policy with higher backorder
        if (abs(b2-b1) < min_backorder_value) | (b2 > b1):
            min_policy_values[i] = m1
        else:
            min_policy_values[i] = max(m2+(bt-b2)*(m2-m1)/(b2-b1), 0)

        # THIS EXCEPTION SEEMS UNNECESSARY (KEEPING COMMENTED TO COME BACK IF NEEDED)
        # Exception: cases where you get less backorder with less inventory
        # if tradeoff_results[-1,2] < tradeoff_results[0,2]:
        #     min_policy_values[i] = tradeoff_results[-1,0]
        
        # Exception: premium SKUs (target is 0 backorder)
        if premium_sku_values[i]:
            min_policy_values[i] = tradeoff_results[-1,0]
        
        # Forcing a minimum threshold to min values
        if min_policy_values[i] < min_stock_allowed:
            min_policy_values[i] = min_stock_allowed
    
        min_max_diff = tradeoff_results[0,1] - tradeoff_results[0,0]
        max_policy_values[i] = min_policy_values[i] + min_max_diff

        # Rounding values if necessary (maybe switch to ceil)
        if min_max_in_days:
            min_policy_values[i] = custom_round(min_policy_values[i], days_of_stock_increments)
            max_policy_values[i] = custom_round(max_policy_values[i], days_of_stock_increments)
        elif integer_demand:
            min_policy_values[i] = round(min_policy_values[i])
            max_policy_values[i] = round(max_policy_values[i])

    return {
        'min_policy_values': min_policy_values,
        'max_policy_values': max_policy_values
    }

# Calculates ceil up to specific fraction
@jit(nopython=True)
def custom_ceil(number, fraction=1):
    return np.ceil(number / fraction) * fraction

# Round to specific fraction
@jit(nopython=True)
def custom_round(number, fraction=1):
    return round(number / fraction) * fraction

### FUNCTIONS - END ###


### APP LAYOUT - START ###
app = dash.Dash(app_name_text)
app.title = app_name_text

# Start tab - Data and parameters
start_tab = dcc.Tab(label=start_tab_text, children=[
    # Left column - Data Processing (processes raw data and creates time_data and prod_data files)
    html.Div(
        [ 
            html.H3(data_processing_text),
            html.P("""
                This should be a client-specific column.
                It's purpose is to process the raw data and create both time_data and prod_data files.
                The user may specify some parameters here (e.g. periods_for_agg_metrics, start and end dates, outliers identification, etc.).
                The button below has no function.
            """, style={'color': 'red'}),
            html.Button(process_data_text, id='process-data-button'),
        ],
        className='six columns',
    ),
    # Right column - Simulation
    html.Div(
        [ 
            html.H3(simulation_text),
            # html.P(days_of_stock_increments_text),
            # dcc.Input(
            #     id="days-of-stock-increments-input",
            #     type="number",
            #     value=1
            # ),
            # html.Br(),
            # html.Br(),
            # html.P(lead_time_multiplier_text),
            # dcc.Input(
            #     id="lead-time-multiplier-input",
            #     type="number",
            #     value=1
            # ),
            # html.Br(),
            # html.Br(),
            # dcc.Checklist(
            #     id='simulation-parameters-checklist',
            #     options=[
            #         {'label': use_new_backorder_metric_text, 'value': 'use-new-backorder-metric'},
            #     ],
            #     value=['use-new-backorder-metric']
            # ),
            # html.Br(),
            html.Button(run_simulation_text, id='run-simulation-button'),
            dash_table.DataTable(id='dummy-table'),   # Required to start rendering the other tables.
        ],
        className='six columns',
    ),
])

# First tab - Item View
item_view_tab = dcc.Tab(label=item_view_text, children=[
    # Left column - Trade-off Analysis
    html.Div(
        [ 
            html.H3(tradeoff_analysis_text),
            html.P(sku_id_text),
            dcc.Dropdown(
                id='sku-dropdown',
                options=[],
                value=None,
            ),
            html.Br(),
            dcc.Graph(id='tradeoff-graph'),
            html.Br(),
            dash_table.DataTable(id='tradeoff-table'),
        ],
        className='six columns',
    ),
    # Right column - Inventory Simulation
    html.Div(
        [ 
            html.H3(inventory_simulation_text),
            html.P(min_text),
            dcc.Input(
                id="min-input",
                type="number",
                value=0
            ),
            html.Br(),
            html.Br(),
            html.P(max_text),
            dcc.Input(
                id="max-input",
                type="number",
                value=0
            ),
            dcc.Graph(id='simulation-graph'),
            html.Br(),
            html.A(
                html.Button(download_graph_data_text),
                id='download-graph-data-csv-link',
                download="simulation_graph_data.csv",
                href="",
                target="_blank"
            ),
            html.Br(),
            html.Br(),
            dcc.Markdown(simulation_results_text),
            html.P(avg_inventory_investment_text_2, id='avg-inventory-result'),
            html.P(backorder_text_2, id='backorder-result'),
            dcc.Markdown(real_performance_text),
            html.P(avg_inventory_investment_text_2, id='real-avg-inventory-result'),
            html.P(backorder_text_2, id='real-backorder-result'),
            dcc.Markdown(product_attributes_text),
            html.P(lead_time_text, id='lead-time-display'),
            html.P(unit_cost_text, id='unit-cost-display')
        ],
        className='six columns',
    ),
])

# Group tabs
group_tabs_list = []

for sku_group_index in (range(len(group_list)) if group_as_input else ['']):
    
    tab_name = group_view_text + group_list[sku_group_index] if group_as_input else whole_view_text
    sku_group = group_list[sku_group_index] if group_as_input else None

    group_tab = dcc.Tab(label=tab_name, children=[
        # Left column - Trade-off Analysis
        html.Div(
            [
                html.H3(tradeoff_analysis_text),
                dcc.Graph(id='tradeoff-graph-whole-view{}'.format(sku_group_index)),
                html.Br(),
                dash_table.DataTable(id='tradeoff-table-whole-view{}'.format(sku_group_index)),
                dcc.Store(id='sku-group-store{}'.format(sku_group_index), data=sku_group),   # Store group data in memory (sku_group)
            ],
            className='six columns',
        ),
        # Right column - SKU Drill Down
        html.Div(
            [
                html.H3(sku_drilldown_text),
                html.P(max_investment_ratio_text),
                dcc.Input(
                    id="max-investment-ratio-input{}".format(sku_group_index),
                    type="number",
                    value=default_investment_ratio
                ),
                dcc.Store(id='memory-store{}'.format(sku_group_index)),   # Store SKUs data in memory (ids, total demand, betas) and real performance for each group
                html.Br(),
                html.Br(),
                dcc.Markdown(simulation_results_text),
                html.P(combined_inventory_investment_text, id='comb-inventory-display{}'.format(sku_group_index)),
                html.P(combined_backorder_text, id='comb-backorder-display{}'.format(sku_group_index)),
                html.P(max_combined_inventory_text, id='max-comb-inventory-display{}'.format(sku_group_index)),
                html.P(combined_avg_ioo_text, id='comb-ioo-display{}'.format(sku_group_index)),
                dcc.Store(id='simulation-results-store{}'.format(sku_group_index)),   # Store simulation results for each group
                dcc.Markdown(real_performance_text),
                html.P(combined_inventory_investment_text, id='real-comb-inventory-display{}'.format(sku_group_index)),
                html.P(combined_backorder_text, id='real-comb-backorder-display{}'.format(sku_group_index)),
                html.P(max_combined_inventory_text, id='real-max-comb-inventory-display{}'.format(sku_group_index)),
                html.A(
                    html.Button(download_policy_text),
                    id='download-policy-csv-link{}'.format(sku_group_index),
                    download="inventory_policy{}.csv".format(sku_group_index),
                    href="",
                    target="_blank"
                ),
                html.A(
                    html.Button(download_orders_text),
                    id='download-orders-csv-link{}'.format(sku_group_index),
                    download="all_orders_series{}.csv".format(sku_group_index),
                    href="",
                    target="_blank"
                ),
                html.A(
                    html.Button(download_results_text),
                    id='download-results-csv-link{}'.format(sku_group_index),
                    download="simulation_results_series{}.csv".format(sku_group_index),
                    href="",
                    target="_blank"
                ),
                html.Br(),
                html.Br(),
                dash_table.DataTable(
                    id='sku-drilldown-table{}'.format(sku_group_index),
                    editable=True,
                    page_size=sku_drilldown_table_page_size,
                    sort_action='native',
                    filter_action='native'
                )
            ],
            className='six columns',
        ),
    ])
    
    group_tabs_list.append(group_tab)

# Last tab - Whole view aggregation tab
if group_as_input:
    whole_view_tab = dcc.Tab(label=whole_view_text, children=[
        # SKU Drill Down - Group Aggregation
        html.Div(
            [
                html.H3(sku_drilldown_text),
                dcc.Markdown(simulation_results_text),
                html.P(combined_inventory_investment_text, id='comb-inventory-display'),
                html.P(combined_backorder_text, id='comb-backorder-display'),
                html.P(max_combined_inventory_text, id='max-comb-inventory-display'),
                html.P(combined_avg_ioo_text, id='comb-ioo-display'),
                dcc.Markdown(real_performance_text),
                html.P(combined_inventory_investment_text, id='real-comb-inventory-display'),
                html.P(combined_backorder_text, id='real-comb-backorder-display'),
                html.P(max_combined_inventory_text, id='real-max-comb-inventory-display'),
                html.A(
                    html.Button(download_policy_text),
                    id='download-policy-csv-link',
                    download="inventory_policy.csv",
                    href="",
                    target="_blank"
                ),
                html.Br(),
                html.Br(),
                dash_table.DataTable(
                    id='sku-drilldown-table',
                    editable=False,
                    page_size=sku_drilldown_table_page_size,
                    sort_action='native',
                    filter_action='native'
                )
            ],
        ),
    ])

# Complete layout
app_tabs_list = [start_tab] + [item_view_tab] + group_tabs_list

if group_as_input:
    app_tabs_list.append(whole_view_tab)

app.layout = html.Div(
    [   
        dcc.Tabs(app_tabs_list),
    ],
    className='row',
)

### APP LAYOUT - END ###


### BACKEND FUNCTIONS FOR APP CALLBACKS - START ###

# Backend for Callback (Whole View): RP => TRADE-OFF GRAPH + TRADE-OFF TABLE + MEMORY STORE (SKU DATA, BETAS)
def update_tradeoff_graph_and_table_and_betas_whole_view(_, sku_group):

    initial_time = time()

    if sku_group is not None:
        prod_data_filtered = prod_data[prod_data.GROUP==sku_group]
        time_data_filtered = time_data[time_data.SKU_ID.isin(prod_data_filtered.SKU_ID.unique())]
    else:
        prod_data_filtered = prod_data
        time_data_filtered = time_data

    sku_id_values = prod_data_filtered.SKU_ID.values
    
    num_skus = sku_id_values.shape[0]

    total_demand_values = np.zeros(num_skus)
    periods_with_demand_values = np.zeros(num_skus)
    beta_0_values = np.zeros(num_skus)
    beta_1_values = np.zeros(num_skus)
    real_inventory_values = np.zeros(num_skus)
    real_backorder_values = np.zeros(num_skus)
    num_dates_values = np.zeros(num_skus)
    max_num_dates = min(time_data_filtered.DATE.unique().shape[0], periods_for_agg_metrics)

    if display_backorder_eom:
        real_backorder_eom_values = np.zeros(num_skus)

    if alternative_forecast_as_input:
        alternative_beta_0_values = np.zeros(num_skus)
        alternative_beta_1_values = np.zeros(num_skus)

    tradeoff_results_list = []

    # Calculating total demand and betas for each sku
    for i in range(num_skus):

        sku_id = sku_id_values[i]

        # Getting SKU data
        sku_time_data = time_data[time_data.SKU_ID==sku_id]
        demand = sku_time_data.DEMAND.values
        inventory_history = sku_time_data.INVENTORY.values

        sku_prod_data = prod_data[prod_data.SKU_ID==sku_id]
        lead_time = sku_prod_data.LEAD_TIME_DAYS.values[0]
        unit_cost = sku_prod_data.UNIT_COST.values[0]
        minimum_lot = sku_prod_data.MINIMUM_LOT.values[0]
        multiple_lot = sku_prod_data.MULT_LOT.values[0]
        replenishment_period_target = sku_prod_data.REPLENISHMENT_PERIOD.values[0]
        review_period = sku_prod_data.REVIEW_PERIOD.values[0]

        if price_as_input:
            unit_value = sku_prod_data.PRICE.values[0]
        else:
            unit_value = unit_cost

        if backorder_as_input:
            backorder_history = sku_time_data.BACKORDER.values
            sales_history = np.zeros(1)
        else:
            sales_history = sku_time_data.SALES.values
            backorder_history = np.zeros(1)

        if forecast_as_input:
            forecast = sku_time_data.FORECAST.values
        else:
            forecast = np.zeros(1)
        
        if alternative_forecast_as_input:
            alternative_forecast = sku_time_data.ALTERNATIVE_FORECAST.values
        else:
            alternative_forecast = np.zeros(1)

        # Creating min-max list
        min_max_list = create_min_max_list(demand, replenishment_period_target, lead_time, days_of_stock_increments, review_period)

        # Creating the trade-off curve
        tradeoff_curve_data = tradeoff_curve_calcs(min_max_list, demand, lead_time, unit_cost, inventory_history, sales_history, backorder_history, forecast, alternative_forecast, minimum_lot, multiple_lot, review_period, periods_for_agg_metrics, lead_time_multiplier)

        # Storing sku data (total demand, betas, number of dates, etc.)
        total_demand_values[i] = demand[-periods_for_agg_metrics:].sum() * unit_value
        periods_with_demand_values[i] = (demand[-periods_for_agg_metrics:]>0).sum()
        beta_0_values[i] = tradeoff_curve_data['beta_0']
        beta_1_values[i] = tradeoff_curve_data['beta_1']
        real_inventory_values[i] = tradeoff_curve_data['real_point'][0,0]
        real_backorder_values[i] = tradeoff_curve_data['real_point'][0,1]
        num_dates_values[i] = demand[-periods_for_agg_metrics:].shape[0]

        if display_backorder_eom:   # Real performance for each SKU - Backorder EOM
            sku_time_data_copy = sku_time_data[['DATE','BACKORDER','DEMAND']].copy()
            sku_time_data_copy['YEAR_MONTH'] = sku_time_data_copy.DATE.apply(lambda x: x[:7])
            sku_time_data_copy = sku_time_data_copy.groupby(by='YEAR_MONTH').agg({
                'BACKORDER': 'last',
                'DEMAND': 'sum'
            })
            sku_time_data_copy = sku_time_data_copy.tail(int(np.ceil(periods_for_agg_metrics/30)))
            if sku_time_data_copy.DEMAND.sum() > 0:
                real_backorder_eom_values[i] = sku_time_data_copy.BACKORDER.sum() / sku_time_data_copy.DEMAND.sum()

        # Storing trade-off results (min, max, inventory, backorder)
        tradeoff_results_list.append( np.concatenate((tradeoff_curve_data['new_min_max_list'], tradeoff_curve_data['points']), axis=1) )

        # Creating the trade-off curve with alternative forecast
        if alternative_forecast_as_input:
            alternative_tradeoff_curve_data = tradeoff_curve_calcs(min_max_list, demand, lead_time, unit_cost, inventory_history, sales_history, backorder_history, alternative_forecast, alternative_forecast, minimum_lot, multiple_lot, review_period, periods_for_agg_metrics, lead_time_multiplier)
            alternative_beta_0_values[i] = alternative_tradeoff_curve_data['beta_0']
            alternative_beta_1_values[i] = alternative_tradeoff_curve_data['beta_1']

    # Exception: when all points have backorder 0 (generally due to high forecasts), beta 1 is close to zero, sometimes positive
    beta_1_values = np.minimum(beta_1_values, max_beta_1_value)
    if alternative_forecast_as_input:
        alternative_beta_1_values = np.minimum(alternative_beta_1_values, max_beta_1_value)

    # Measuring the distance between the two trade-off curves
    if alternative_forecast_as_input:
        x_original_curves = (np.log(forecast_comparison_stockout) - beta_0_values) / beta_1_values
        x_alternative_curves = (np.log(forecast_comparison_stockout) - alternative_beta_0_values) / alternative_beta_1_values
        distance_between_curves = (x_alternative_curves - x_original_curves) / np.maximum(x_original_curves, x_alternative_curves)

    # List with inverse derivative values ($ invested in inventory / % reduced in backorder)
    inverse_derivative_values = np.array(investment_ratio_list)

    num_derivatives = inverse_derivative_values.shape[0]

    combined_avg_inventory_investment_values = np.zeros(num_derivatives)
    combined_backorder_values = np.zeros(num_derivatives)

    if alternative_forecast_as_input:
        alternative_combined_avg_inventory_investment_values = np.zeros(num_derivatives)
        alternative_combined_backorder_values = np.zeros(num_derivatives)

    # Calculating combined trade-off curve
    for i in range(num_derivatives):

        derivative = -1/inverse_derivative_values[i]

        whole_view_tradeoff_data = whole_view_tradeoff_calcs(total_demand_values, beta_0_values, beta_1_values, derivative, num_dates_values, max_num_dates)

        combined_avg_inventory_investment_values[i] = whole_view_tradeoff_data['combined_avg_inventory_investment']
        combined_backorder_values[i] = whole_view_tradeoff_data['combined_backorder']

        if alternative_forecast_as_input:
            alternative_whole_view_tradeoff_data = whole_view_tradeoff_calcs(total_demand_values, alternative_beta_0_values, alternative_beta_1_values, derivative, num_dates_values, max_num_dates)
            alternative_combined_avg_inventory_investment_values[i] = alternative_whole_view_tradeoff_data['combined_avg_inventory_investment']
            alternative_combined_backorder_values[i] = alternative_whole_view_tradeoff_data['combined_backorder']

    # Curve fit (log model)
    curve_fit, beta_0, beta_1 = curve_fit_log_model(combined_avg_inventory_investment_values, combined_backorder_values)

    if alternative_forecast_as_input:
        alternative_curve_fit, alternative_beta_0, alternative_beta_1 = curve_fit_log_model(alternative_combined_avg_inventory_investment_values, alternative_combined_backorder_values)

    # Calculating real stockout (or backorder) for all products (Real aggregated results)
    if lost_sale_bool:
        df_tmp = time_data_filtered.groupby(by='SKU_ID').tail(periods_for_agg_metrics)
        if price_as_input:
            df_tmp = df_tmp.merge(prod_data[['SKU_ID','PRICE']], on='SKU_ID', how='left')
            df_tmp['DEMAND_VALUE'] = df_tmp.DEMAND * df_tmp.PRICE
            df_tmp['SALES_VALUE'] = df_tmp.SALES * df_tmp.PRICE
        else:
            df_tmp = df_tmp.merge(prod_data[['SKU_ID','UNIT_COST']], on='SKU_ID', how='left')
            df_tmp['DEMAND_VALUE'] = df_tmp.DEMAND * df_tmp.UNIT_COST
            df_tmp['SALES_VALUE'] = df_tmp.SALES * df_tmp.UNIT_COST
        real_backorder_agg = 1 - df_tmp.SALES_VALUE.sum() / df_tmp.DEMAND_VALUE.sum()
    else:
        if backorder_as_input:
            df_tmp = time_data_filtered.copy()
            df_tmp['POSITIVE_BACKORDER'] = df_tmp.BACKORDER>0
            df_tmp = df_tmp.groupby(by='SKU_ID').tail(periods_for_agg_metrics)
            df_tmp = df_tmp.groupby(by='SKU_ID').agg({'DEMAND': 'sum', 'BACKORDER': 'sum', 'POSITIVE_BACKORDER': 'mean'}).reset_index()
        else:
            df_tmp = time_data_filtered.groupby(by='SKU_ID').agg({'DEMAND': 'cumsum', 'SALES': 'cumsum'})
            df_tmp = time_data_filtered.SKU_ID.to_frame().join(df_tmp, how='left')
            df_tmp['BACKORDER'] = df_tmp.DEMAND - df_tmp.SALES   # + initial backorder ???
            df_tmp['POSITIVE_BACKORDER'] = df_tmp.BACKORDER>0
            df_tmp = df_tmp.groupby(by='SKU_ID').tail(periods_for_agg_metrics)
            df_tmp = df_tmp.groupby(by='SKU_ID').agg({'DEMAND': 'last', 'BACKORDER': 'sum', 'POSITIVE_BACKORDER': 'mean'}).reset_index()
        if use_new_backorder_metric:
            df_tmp['BO_METRIC'] = df_tmp.POSITIVE_BACKORDER
        else:
            df_tmp['BO_METRIC'] = df_tmp.BACKORDER / df_tmp.DEMAND
        if price_as_input:
            df_tmp = df_tmp.merge(prod_data[['SKU_ID','PRICE']], on='SKU_ID', how='left')
            df_tmp['DEMAND_VALUE'] = df_tmp.DEMAND * df_tmp.PRICE
        else:
            df_tmp = df_tmp.merge(prod_data[['SKU_ID','UNIT_COST']], on='SKU_ID', how='left')
            df_tmp['DEMAND_VALUE'] = df_tmp.DEMAND * df_tmp.UNIT_COST
        real_backorder_agg = (df_tmp.BO_METRIC * df_tmp.DEMAND_VALUE).sum() / df_tmp.DEMAND_VALUE.sum()

    # Calculating real inventory investment for all products
    time_data_unit_cost = time_data_filtered[['SKU_ID','DATE','INVENTORY']].merge(prod_data[['SKU_ID','UNIT_COST']], on='SKU_ID', how='left')
    time_data_unit_cost['INVENTORY_COST'] = time_data_unit_cost.UNIT_COST * time_data_unit_cost.INVENTORY
    real_avg_inventory_investment_agg = time_data_unit_cost.groupby('DATE').agg({'INVENTORY_COST': 'sum'}).INVENTORY_COST.values[-periods_for_agg_metrics:].mean()

    real_point_agg = np.array([real_avg_inventory_investment_agg, real_backorder_agg], ndmin=2)

    # Calculating real max combined inventory
    if units_per_pallet_as_input:
        time_data_merged = time_data_filtered.merge(prod_data[['SKU_ID','UNITS_PER_PALLET']], how='left', on='SKU_ID')
        time_data_merged['INVENTORY'] = np.ceil(time_data_merged['INVENTORY'] / time_data_merged['UNITS_PER_PALLET'])
        real_max_combined_inventory = time_data_merged.groupby('DATE').agg({'INVENTORY': 'sum'}).INVENTORY.values[-periods_for_agg_metrics:].max()
    else:
        real_max_combined_inventory = time_data_filtered.groupby('DATE').agg({'INVENTORY': 'sum'}).INVENTORY.values[-periods_for_agg_metrics:].max()

    # Creating the combined trade-off table
    combined_tradeoff_table = pd.DataFrame({
        max_investment_ratio_text: inverse_derivative_values,
        approx_inventory_investment_text: combined_avg_inventory_investment_values,
        approx_backorder_text: combined_backorder_values
    })
    combined_tradeoff_table[approx_backorder_text] = combined_tradeoff_table[approx_backorder_text].apply(lambda x: round(x*backorder_metric_multiplier,2))
    combined_tradeoff_table[approx_inventory_investment_text] = combined_tradeoff_table[approx_inventory_investment_text].apply(lambda x: round(x,2))

    # Store dict - Dictionary containing data to be stored in memory
    store_dict = {
        'sku_id_values': sku_id_values,
        'total_demand_values': total_demand_values,
        'periods_with_demand_values': periods_with_demand_values,
        'beta_0_values': beta_0_values,
        'beta_1_values': beta_1_values,
        'real_inventory_values': real_inventory_values,
        'real_backorder_values': real_backorder_values,
        'tradeoff_results_list': tradeoff_results_list,
        'num_dates_values': num_dates_values,
        'max_num_dates': max_num_dates,
        'real_avg_inventory_investment_agg': real_avg_inventory_investment_agg,
        'real_backorder_agg': real_backorder_agg,
        'real_max_combined_inventory': real_max_combined_inventory
    }

    if display_backorder_eom:
        store_dict['real_backorder_eom_values'] = real_backorder_eom_values

    if alternative_forecast_as_input:
        store_dict['distance_between_curves'] = distance_between_curves

    # Dash graph definition
    y_axis_upper_limit_whole_view = max(np.max(combined_backorder_values*backorder_metric_multiplier), np.max(real_point_agg[:,1]*backorder_metric_multiplier), backorder_metric_multiplier) if allow_backorder_above_1 else backorder_metric_multiplier
    combined_tradeoff_graph_dict = {
        'data': [{
            'x': combined_avg_inventory_investment_values,
            'y': combined_backorder_values*backorder_metric_multiplier,
            'mode': 'markers',
            'name': agg_fit_label_text
        },
        {
            'x': curve_fit[:,0],
            'y': curve_fit[:,1]*backorder_metric_multiplier,
            'mode': 'lines',
            'marker': {'color': 'red'},
            'name': new_fit_label_text
        },
        {
            'x': real_point_agg[:,0],
            'y': real_point_agg[:,1]*backorder_metric_multiplier,
            'mode': 'markers',
            'marker': {'size': 10, 'color': 'brown'},
            'name': real_label_text
        }
        ],
        'layout': {
            'margin': {'l': 40, 'r': 0, 't': 20, 'b': 30},
            'xaxis': {'title': approx_inventory_investment_text},
            'yaxis': {'title': approx_backorder_text, 'range': [0, y_axis_upper_limit_whole_view]},
            'hovermode': 'closest'
        }
    }

    if alternative_forecast_as_input:
        combined_tradeoff_graph_dict['data'].extend([{
            'x': alternative_combined_avg_inventory_investment_values,
            'y': alternative_combined_backorder_values*backorder_metric_multiplier,
            'mode': 'markers',
            'marker': {'color': 'black'},
            'name': agg_fit_alt_label_text
        },
        {
            'x': alternative_curve_fit[:,0],
            'y': alternative_curve_fit[:,1]*backorder_metric_multiplier,
            'mode': 'lines',
            'marker': {'color': 'green'},
            'name': new_fit_alt_label_text
        }])

    # Real combined performance - String outputs
    real_avg_inventory_investment_agg_string = "{} {:,.2f}".format(combined_inventory_investment_text, real_avg_inventory_investment_agg)
    real_backorder_agg_string = combined_backorder_text + str(round(real_backorder_agg*backorder_metric_multiplier,2)) + backorder_metric_unit_text_2
    real_max_combined_inventory_string = "{} {:,.1f} {}".format(max_combined_inventory_text, real_max_combined_inventory, max_combined_inventory_units_text)
    
    # Real combined performance - Backorder EOM
    if display_backorder_eom:
        time_data_copy = time_data_filtered[['SKU_ID','DATE','BACKORDER','DEMAND']].copy()
        
        # Adjusting BO as a % of revenue, not quantity
        unit_value_column = 'PRICE' if price_as_input else 'UNIT_COST'
        time_data_copy = time_data_copy.merge(prod_data[['SKU_ID', unit_value_column]], on='SKU_ID', how='left')
        time_data_copy['BACKORDER'] = time_data_copy.BACKORDER * time_data_copy[unit_value_column]
        time_data_copy['DEMAND'] = time_data_copy.DEMAND * time_data_copy[unit_value_column]
        time_data_copy.drop(columns=['SKU_ID', unit_value_column], inplace=True)

        time_data_copy = time_data_copy.groupby(by='DATE').sum().reset_index()
        time_data_copy['YEAR_MONTH'] = time_data_copy.DATE.apply(lambda x: x[:7])
        time_data_copy = time_data_copy.groupby(by=['YEAR_MONTH']).agg({
            'BACKORDER': 'last',
            'DEMAND': 'sum'
        })
        time_data_copy = time_data_copy.tail(int(np.ceil(periods_for_agg_metrics/30)))
        real_backorder_agg_eom = time_data_copy.BACKORDER.sum() / time_data_copy.DEMAND.sum()
        real_backorder_agg_string += ' (' + str(round(real_backorder_agg_eom*100,2)) + '% '+eom_text+')'

    print('Whole view processing time (group = {}): {:.2f}'.format(sku_group, time() - initial_time))

    return (
        combined_tradeoff_graph_dict,
        combined_tradeoff_table.to_dict('records'),
        [{"name": i, "id": i} for i in combined_tradeoff_table.columns],
        store_dict,
        real_avg_inventory_investment_agg_string,
        real_backorder_agg_string,
        real_max_combined_inventory_string
    )

# Backend for Callback (Whole View): MEMORY STORE + MAX INVESTMENT RATIO => SKU DRILL-DOWN TABLE
def update_sku_drilldown_whole_view(max_investment_ratio, memory_store, sku_group):

    if memory_store is None:
        return None, None

    initial_time = time()

    if sku_group is not None:
        prod_data_filtered = prod_data[prod_data.GROUP==sku_group]
        time_data_filtered = time_data[time_data.SKU_ID.isin(prod_data_filtered.SKU_ID.unique())]
    else:
        prod_data_filtered = prod_data
        time_data_filtered = time_data

    derivative = -1/max_investment_ratio

    total_demand_values = np.array(memory_store['total_demand_values'])
    periods_with_demand_values = np.array(memory_store['periods_with_demand_values'])
    beta_0_values = np.array(memory_store['beta_0_values'])
    beta_1_values = np.array(memory_store['beta_1_values'])
    real_inventory_values = np.array(memory_store['real_inventory_values'])
    real_backorder_values = np.array(memory_store['real_backorder_values'])
    sku_id_values = np.array(memory_store['sku_id_values'])
    num_dates_values = np.array(memory_store['num_dates_values'])
    max_num_dates = memory_store['max_num_dates']

    if display_backorder_eom:
        real_backorder_eom_values = np.array(memory_store['real_backorder_eom_values'])

    if segment_premium_skus:
        premium_sku_values = prod_data_filtered.PREMIUM_SKU.values
    else:
        premium_sku_values = np.zeros(sku_id_values.shape[0])
    
    if use_fixed_backorder_target:
        backorder_target_values = prod_data_filtered.BACKORDER_TARGET.values
    else:
        backorder_target_values = np.zeros(sku_id_values.shape[0])

    whole_view_tradeoff_data = whole_view_tradeoff_calcs(total_demand_values, beta_0_values, beta_1_values, derivative, num_dates_values, max_num_dates)

    # Min-max interpolation
    tradeoff_results_list = memory_store['tradeoff_results_list']
    backorder_values = whole_view_tradeoff_data['backorder_values']

    min_max_interpolation_output = min_max_interpolation(tradeoff_results_list, backorder_values, premium_sku_values, days_of_stock_increments, backorder_target_values)

    # Simulating for all SKUs with interpolated min-max values
    num_skus = sku_id_values.shape[0]

    refined_backorder_values = np.zeros(num_skus)
    refined_avg_inventory_investment_values = np.zeros(num_skus)
    refined_avg_ioo_values = np.zeros(num_skus)

    if display_backorder_eom:
        refined_backorder_eom_values = np.zeros(num_skus)

    for i in range(num_skus):

        sku_id = sku_id_values[i]

        # Getting SKU data
        sku_time_data = time_data[time_data.SKU_ID==sku_id]
        demand = sku_time_data.DEMAND.values
        dates = sku_time_data.DATE.values

        sku_prod_data = prod_data[prod_data.SKU_ID==sku_id]
        lead_time = sku_prod_data.LEAD_TIME_DAYS.values[0]
        unit_cost = sku_prod_data.UNIT_COST.values[0]
        minimum_lot = sku_prod_data.MINIMUM_LOT.values[0]
        multiple_lot = sku_prod_data.MULT_LOT.values[0]
        replenishment_period_target = sku_prod_data.REPLENISHMENT_PERIOD.values[0]
        review_period = sku_prod_data.REVIEW_PERIOD.values[0]
        
        if ioo_unit_cost_as_input:
            ioo_unit_cost = sku_prod_data.IOO_UNIT_COST.values[0]
        else:
            ioo_unit_cost = unit_cost

        if max_days_of_inventory_as_input:
            max_limit_inventory = sku_prod_data.MAX_DAYS_OF_INVENTORY.values[0]
        else:
            max_limit_inventory = 0

        if forecast_as_input:
            forecast = sku_time_data.FORECAST.values
        else:
            forecast = np.zeros(1)

        if adjust_high_forecasts:
            alternative_forecast = sku_time_data.ALTERNATIVE_FORECAST.values
        else:
            alternative_forecast = np.zeros(1)

        min_inventory = min_max_interpolation_output['min_policy_values'][i]
        max_inventory = min_max_interpolation_output['max_policy_values'][i]
        
        # Max Inventory Limit Case
        if max_days_of_inventory_as_input and (max_inventory > max_limit_inventory):
            max_inventory = max_limit_inventory
            min_max_interpolation_output['max_policy_values'][i] = max_inventory
            min_inventory = max(max_limit_inventory - replenishment_period_target,0)
            min_max_interpolation_output['min_policy_values'][i] = min_inventory
        
        # Simulation
        inventory_bod, inventory_eod, in_transit_bod, in_transit_eod, backorder_bod, backorder_eod, backorder_new, orders, receipts, shipments = min_max_simulation(
            min_inventory, max_inventory, demand, lead_time, forecast, alternative_forecast, minimum_lot, multiple_lot, days_of_stock_increments, review_period, lead_time_multiplier
        )

        # Results
        refined_avg_inventory_investment_values[i] = inventory_eod[-periods_for_agg_metrics:].mean() * unit_cost
        refined_avg_ioo_values[i] = in_transit_eod[-periods_for_agg_metrics:].mean() * ioo_unit_cost
        if lost_sale_bool or not use_new_backorder_metric:
            refined_backorder_values[i] = backorder_eod[-periods_for_agg_metrics:].sum() / demand[-periods_for_agg_metrics:].sum()
        else:
            refined_backorder_values[i] = (backorder_eod[-periods_for_agg_metrics:]>0).sum() / backorder_eod[-periods_for_agg_metrics:].shape[0]

        if display_backorder_eom:   # Simulation results for each SKU - Backorder EOM
            sku_time_data_copy = sku_time_data[['DATE','DEMAND']].copy()
            sku_time_data_copy['BACKORDER'] = backorder_eod
            sku_time_data_copy['YEAR_MONTH'] = sku_time_data_copy.DATE.apply(lambda x: x[:7])
            sku_time_data_copy = sku_time_data_copy.groupby(by='YEAR_MONTH').agg({
                'BACKORDER': 'last',
                'DEMAND': 'sum'
            })
            sku_time_data_copy = sku_time_data_copy.tail(int(np.ceil(periods_for_agg_metrics/30)))
            if sku_time_data_copy.DEMAND.sum() > 0:
                refined_backorder_eom_values[i] = sku_time_data_copy.BACKORDER.sum() / sku_time_data_copy.DEMAND.sum()

    # Creating the sku drill-down table
    sku_drilldown_table = pd.DataFrame({
        sku_id_text: sku_id_values,
        min_text: min_max_interpolation_output['min_policy_values'],
        max_text: min_max_interpolation_output['max_policy_values'],
        avg_inventory_investment_text_1: refined_avg_inventory_investment_values,
        real_inventory_investment_text: real_inventory_values,
        delta_inventory_investment_text: refined_avg_inventory_investment_values - real_inventory_values,
        backorder_text_1: refined_backorder_values,
        real_backorder_text: real_backorder_values,
        delta_backorder_text: refined_backorder_values - real_backorder_values,
        avg_ioo_text: refined_avg_ioo_values
    })

    # Including a column with min and max in units
    if min_max_in_days and forecast_as_input and not additive_forecast:
        sku_drilldown_table.insert(3, min_un_text, min_max_interpolation_output['min_policy_values'])
        sku_drilldown_table.insert(4, max_un_text, min_max_interpolation_output['max_policy_values'])

        last_date = time_data_filtered.DATE.max()
        df_last_forecast = time_data_filtered.loc[time_data_filtered.DATE==last_date, ['SKU_ID','FORECAST']]
        df_last_forecast.columns = [sku_id_text, 'FORECAST']

        sku_drilldown_table = sku_drilldown_table.merge(df_last_forecast, on=sku_id_text, how='left')
        sku_drilldown_table.fillna(0, inplace=True)

        sku_drilldown_table[min_un_text] = sku_drilldown_table[min_un_text] * sku_drilldown_table.FORECAST
        sku_drilldown_table[max_un_text] = sku_drilldown_table[max_un_text] * sku_drilldown_table.FORECAST

        sku_drilldown_table.drop(columns='FORECAST', inplace=True)

        if integer_demand:
            sku_drilldown_table[min_un_text] = sku_drilldown_table[min_un_text].round(0).astype(int)
            sku_drilldown_table[max_un_text] = sku_drilldown_table[max_un_text].round(0).astype(int)
        else:
            sku_drilldown_table[min_un_text] = sku_drilldown_table[min_un_text].round(4)
            sku_drilldown_table[max_un_text] = sku_drilldown_table[max_un_text].round(4)
    
    sku_drilldown_table[backorder_text_1] = sku_drilldown_table[backorder_text_1].apply(lambda x: round(x*backorder_metric_multiplier,2))
    sku_drilldown_table[avg_inventory_investment_text_1] = sku_drilldown_table[avg_inventory_investment_text_1].apply(lambda x: round(x,2))
    sku_drilldown_table[avg_ioo_text] = sku_drilldown_table[avg_ioo_text].apply(lambda x: round(x,2))

    sku_drilldown_table[real_backorder_text] = sku_drilldown_table[real_backorder_text].apply(lambda x: round(x*backorder_metric_multiplier,2))
    sku_drilldown_table[real_inventory_investment_text] = sku_drilldown_table[real_inventory_investment_text].apply(lambda x: round(x,2))
    
    sku_drilldown_table[delta_backorder_text] = sku_drilldown_table[delta_backorder_text].apply(lambda x: round(x*backorder_metric_multiplier,2))
    sku_drilldown_table[delta_inventory_investment_text] = sku_drilldown_table[delta_inventory_investment_text].apply(lambda x: round(x,2))

    if not integer_demand:
        sku_drilldown_table[min_text] = sku_drilldown_table[min_text].apply(lambda x: round(x,4))
        sku_drilldown_table[max_text] = sku_drilldown_table[max_text].apply(lambda x: round(x,4))
    
    if display_backorder_eom:
        sku_drilldown_table[bo_eom_text] = np.around(refined_backorder_eom_values*100, 2)
        sku_drilldown_table[real_bo_eom_text] = np.around(real_backorder_eom_values*100, 2)

    sku_drilldown_table[demand_value_text] = np.around(total_demand_values, 2)
    sku_drilldown_table[demand_periods_text] = periods_with_demand_values
    sku_drilldown_table[evaluation_periods_text] = num_dates_values

    if alternative_forecast_as_input:
        sku_drilldown_table[curves_distance_text] = np.around(memory_store['distance_between_curves'], 4)

    print('SKU drilldown (part 1) processing time (group = {}): {:.2f}'.format(sku_group, time() - initial_time))
    
    return (
        sku_drilldown_table.to_dict('records'),
        [{"name": i, "id": i} for i in sku_drilldown_table.columns]
    )

# Backend for Callback (Whole View): MEMORY STORE + SKU DRILL-DOWN TABLE => COMBINED RESULTS + ORDERS CSV
def update_whole_view_simulated_point(sku_drilldown_data_list, memory_store, sku_group):
    
    if memory_store is None:
        return None, None, None, None, None, None, None
    if sku_drilldown_data_list is None:
        return None, None, None, None, None, None, None
    
    initial_time = time()

    if sku_group is not None:
        prod_data_filtered = prod_data[prod_data.GROUP==sku_group]
        time_data_filtered = time_data[time_data.SKU_ID.isin(prod_data_filtered.SKU_ID.unique())]
    else:
        prod_data_filtered = prod_data
        time_data_filtered = time_data
    
    total_demand_values = np.array(memory_store['total_demand_values'])
    sku_drilldown_data = pd.DataFrame(sku_drilldown_data_list)
    sku_id_values = sku_drilldown_data[sku_id_text].values
    min_policy_values = sku_drilldown_data[min_text].values
    max_policy_values = sku_drilldown_data[max_text].values

    # Simulating for all SKUs
    num_skus = sku_id_values.shape[0]

    refined_backorder_values = np.zeros(num_skus)
    refined_avg_inventory_investment_values = np.zeros(num_skus)
    
    cumulative_arrays_max_size = time_data_filtered.shape[0]
    cumulative_arrays_size = 0

    cumulative_dates_array = np.empty(cumulative_arrays_max_size, dtype=object)
    cumulative_inventory_eod_array = np.empty(cumulative_arrays_max_size)
    cumulative_inventory_eod_cost_array = np.empty(cumulative_arrays_max_size)
    cumulative_ioo_eod_cost_array = np.empty(cumulative_arrays_max_size)
    cumulative_orders_array = np.empty(cumulative_arrays_max_size)
    cumulative_backorder_eod_array = np.empty(cumulative_arrays_max_size)
    cumulative_demand_array = np.empty(cumulative_arrays_max_size)
    cumulative_sku_id_array = np.empty(cumulative_arrays_max_size, dtype=object)

    for i in range(num_skus):

        sku_id = sku_id_values[i]

        # Getting SKU data
        sku_time_data = time_data[time_data.SKU_ID==sku_id]
        demand = sku_time_data.DEMAND.values
        dates = sku_time_data.DATE.values

        sku_prod_data = prod_data[prod_data.SKU_ID==sku_id]
        lead_time = sku_prod_data.LEAD_TIME_DAYS.values[0]
        unit_cost = sku_prod_data.UNIT_COST.values[0]
        minimum_lot = sku_prod_data.MINIMUM_LOT.values[0]
        multiple_lot = sku_prod_data.MULT_LOT.values[0]
        replenishment_period_target = sku_prod_data.REPLENISHMENT_PERIOD.values[0]
        review_period = sku_prod_data.REVIEW_PERIOD.values[0]

        if ioo_unit_cost_as_input:
            ioo_unit_cost = sku_prod_data.IOO_UNIT_COST.values[0]
        else:
            ioo_unit_cost = unit_cost
        
        if forecast_as_input:
            forecast = sku_time_data.FORECAST.values
        else:
            forecast = np.zeros(1)

        if adjust_high_forecasts:
            alternative_forecast = sku_time_data.ALTERNATIVE_FORECAST.values
        else:
            alternative_forecast = np.zeros(1)

        if min_max_in_days or integer_demand:
            min_inventory = int(min_policy_values[i])
            max_inventory = int(max_policy_values[i])
        else:
            min_inventory = float(min_policy_values[i])
            max_inventory = float(max_policy_values[i])
        
        # Simulation
        inventory_bod, inventory_eod, in_transit_bod, in_transit_eod, backorder_bod, backorder_eod, backorder_new, orders, receipts, shipments = min_max_simulation(
            min_inventory, max_inventory, demand, lead_time, forecast, alternative_forecast, minimum_lot, multiple_lot, days_of_stock_increments, review_period, lead_time_multiplier
        )

        # Results
        refined_avg_inventory_investment_values[i] = inventory_eod[-periods_for_agg_metrics:].mean() * unit_cost
        if lost_sale_bool or not use_new_backorder_metric:
            refined_backorder_values[i] = backorder_eod[-periods_for_agg_metrics:].sum() / demand[-periods_for_agg_metrics:].sum()
        else:
            refined_backorder_values[i] = (backorder_eod[-periods_for_agg_metrics:]>0).sum() / backorder_eod[-periods_for_agg_metrics:].shape[0]

        num_dates = dates.shape[0]

        cumulative_inventory_eod_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = inventory_eod
        cumulative_inventory_eod_cost_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = inventory_eod * unit_cost
        cumulative_ioo_eod_cost_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = in_transit_eod * ioo_unit_cost
        cumulative_dates_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = dates
        cumulative_orders_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = orders
        cumulative_backorder_eod_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = backorder_eod
        cumulative_demand_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = demand
        cumulative_sku_id_array[cumulative_arrays_size:cumulative_arrays_size+num_dates] = sku_id

        cumulative_arrays_size += num_dates
    
    # Cutting cumulative arrays if necessary
    if cumulative_arrays_size < cumulative_arrays_max_size:
        cumulative_inventory_eod_array = cumulative_inventory_eod_array[:cumulative_arrays_size]
        cumulative_inventory_eod_cost_array = cumulative_inventory_eod_cost_array[:cumulative_arrays_size]
        cumulative_ioo_eod_cost_array = cumulative_ioo_eod_cost_array[:cumulative_arrays_size]
        cumulative_dates_array = cumulative_dates_array[:cumulative_arrays_size]
        cumulative_orders_array = cumulative_orders_array[:cumulative_arrays_size]
        cumulative_backorder_eod_array = cumulative_backorder_eod_array[:cumulative_arrays_size]
        cumulative_demand_array = cumulative_demand_array[:cumulative_arrays_size]

    # Combined results (Simulation aggregated results)
    combined_backorder = (refined_backorder_values*total_demand_values).sum() / total_demand_values.sum()

    inventory_cost_df = pd.DataFrame({'inventory_cost_eod': cumulative_inventory_eod_cost_array, 'dates': cumulative_dates_array})
    combined_avg_inventory_investment = inventory_cost_df.groupby(by='dates').agg({'inventory_cost_eod': 'sum'}).values[-periods_for_agg_metrics:].mean()

    ioo_cost_df = pd.DataFrame({'ioo_cost_eod': cumulative_ioo_eod_cost_array, 'dates': cumulative_dates_array})
    combined_avg_ioo_investment = ioo_cost_df.groupby(by='dates').agg({'ioo_cost_eod': 'sum'}).values[-periods_for_agg_metrics:].mean()

    # Calculating simulated max combined inventory
    if units_per_pallet_as_input:
        inventory_df = pd.DataFrame({'SKU_ID':cumulative_sku_id_array, 'INVENTORY_EOD': cumulative_inventory_eod_array, 'DATE': cumulative_dates_array})
        inventory_df = inventory_df.merge(prod_data[['SKU_ID','UNITS_PER_PALLET']], how='left', on='SKU_ID')
        inventory_df['INVENTORY_EOD'] = np.ceil(inventory_df['INVENTORY_EOD'] / inventory_df['UNITS_PER_PALLET'])
    else:
        inventory_df = pd.DataFrame({'INVENTORY_EOD': cumulative_inventory_eod_array, 'DATE': cumulative_dates_array})
    combined_inventory_series = inventory_df.groupby(by='DATE').agg({'INVENTORY_EOD': 'sum'}).reset_index()
    max_combined_inventory = combined_inventory_series.INVENTORY_EOD.values[-periods_for_agg_metrics:].max()
    
    # Orders CSV file
    orders_df = pd.DataFrame({'SKU_ID': cumulative_sku_id_array, 'DATE': cumulative_dates_array, 'ORDERS': cumulative_orders_array})
    orders_csv_string = orders_df.to_csv(index=False, encoding='utf-8', sep='|')
    orders_csv_string = "data:text/csv;charset=utf-8," + urllib.parse.quote(orders_csv_string)

    # Results (of the simulation) CSV file
    results_df = pd.DataFrame({
        'SKU_ID': cumulative_sku_id_array,
        'DATE': cumulative_dates_array,
        'INVENTORY': cumulative_inventory_eod_array,
        'BACKORDER': cumulative_backorder_eod_array
    })
    results_csv_string = results_df.to_csv(index=False, encoding='utf-8', sep='|')
    results_csv_string = "data:text/csv;charset=utf-8," + urllib.parse.quote(results_csv_string)

    # Saving simulation results for each group
    simulation_results_store_dict = {
        'combined_avg_inventory_investment': combined_avg_inventory_investment,
        'combined_avg_ioo_investment': combined_avg_ioo_investment,
        'combined_backorder': combined_backorder,
        'max_combined_inventory': max_combined_inventory,
        'group_total_demand_value': total_demand_values.astype(float).sum()
    }

    # Simulation combined results - String outputs
    avg_inventory_investment_agg_string = "{} {:,.2f}".format(combined_inventory_investment_text, combined_avg_inventory_investment)
    avg_ioo_investment_agg_string = "{} {:,.2f}".format(combined_avg_ioo_text, combined_avg_ioo_investment)
    backorder_agg_string = combined_backorder_text + str(round(combined_backorder*backorder_metric_multiplier,2)) + backorder_metric_unit_text_2
    max_combined_inventory_string = "{} {:,.1f} {}".format(max_combined_inventory_text, max_combined_inventory, max_combined_inventory_units_text)

    # Average order delay due to capacity constraints
    if display_estimated_avg_order_delay:
        
        total_orders_df = orders_df.groupby(by='DATE')['ORDERS'].sum().reset_index()

        total_orders_df['EXCESS_ORDERS'] = 0

        for index, row in total_orders_df.iterrows():
            if index == 0:
                total_orders_df.loc[index, 'EXCESS_ORDERS'] = max(row['ORDERS'] - maximum_order_capacity, 0)
            else:
                total_orders_df.loc[index, 'EXCESS_ORDERS'] = max(row['ORDERS'] + total_orders_df.loc[index-1, 'EXCESS_ORDERS'] - maximum_order_capacity, 0)

        estimated_avg_order_delay = total_orders_df['EXCESS_ORDERS'].sum() / total_orders_df['ORDERS'].sum()

        backorder_agg_string += ' +{:.2f} {}'.format(estimated_avg_order_delay, days_text)

    # Simulation combined results - Backorder EOM
    if display_backorder_eom:
        backorder_eom_df = pd.DataFrame({
            'SKU_ID': cumulative_sku_id_array,
            'DATE': cumulative_dates_array,
            'BACKORDER': cumulative_backorder_eod_array,
            'DEMAND': cumulative_demand_array
        })

        # Adjusting BO as a % of revenue, not quantity
        unit_value_column = 'PRICE' if price_as_input else 'UNIT_COST'
        backorder_eom_df = backorder_eom_df.merge(prod_data[['SKU_ID', unit_value_column]], on='SKU_ID', how='left')
        backorder_eom_df['BACKORDER'] = backorder_eom_df.BACKORDER * backorder_eom_df[unit_value_column]
        backorder_eom_df['DEMAND'] = backorder_eom_df.DEMAND * backorder_eom_df[unit_value_column]
        backorder_eom_df.drop(columns=['SKU_ID', unit_value_column], inplace=True)

        backorder_eom_df = backorder_eom_df.groupby(by='DATE').sum().reset_index()
        backorder_eom_df['YEAR_MONTH'] = backorder_eom_df.DATE.apply(lambda x: x[:7])
        backorder_eom_df = backorder_eom_df.groupby(by=['YEAR_MONTH']).agg({
            'BACKORDER': 'last',
            'DEMAND': 'sum'
        })
        backorder_eom_df = backorder_eom_df.tail(int(np.ceil(periods_for_agg_metrics/30)))
        backorder_agg_eom = backorder_eom_df.BACKORDER.sum() / backorder_eom_df.DEMAND.sum()
        backorder_agg_string += ' (' + str(round(backorder_agg_eom*100,2)) + '% '+eom_text+')'

    print('SKU drilldown (part 2) processing time (group = {}): {:.2f}'.format(sku_group, time() - initial_time))

    return (
        avg_inventory_investment_agg_string,
        avg_ioo_investment_agg_string,
        backorder_agg_string,
        max_combined_inventory_string,
        orders_csv_string,
        results_csv_string,
        simulation_results_store_dict
    )

# Backend for Callback (Whole View): TRADE-OFF TABLE => MAX INVESTMENT RATIO
def update_max_investment_ratio_input(data, end_cell):
    
    if end_cell is None:
        return default_investment_ratio

    row = data[end_cell['row']]

    return row[max_investment_ratio_text]

# Backend for Callback (Whole View): SKU DRILL-DOWN TABLE => INVENTORY POLICY CSV
def update_download_link(data_dict):
    df = pd.DataFrame(data_dict)
    policy_csv_string = df.to_csv(index=False, encoding='utf-8', sep='|')
    policy_csv_string = "data:text/csv;charset=utf-8," + urllib.parse.quote(policy_csv_string)
    return policy_csv_string

### BACKEND FUNCTIONS FOR APP CALLBACKS - END ###


### APP CALLBACKS - START ###

# Callback: RUN SIMULATION BUTTON => SKU DROPDOWN
@app.callback(
    [Output('sku-dropdown', 'options'),
    Output('sku-dropdown', 'value')],
    [Input('run-simulation-button', 'n_clicks')],
    prevent_initial_call=True
)
def read_processed_data_and_update_sku_dropdown(_):

    # Reading data files
    global time_data, prod_data
    
    if integer_demand:
        time_data = pd.read_csv(data_path+'time_data.csv', sep='|', dtype={
            'SKU_ID': object,
            'DATE': object,
            'DEMAND': int,
            'INVENTORY': int,
            'SALES': int,
            'BACKORDER': int,
            'FORECAST': float,
            'ALTERNATIVE_FORECAST': float
        })
    else:
        time_data = pd.read_csv(data_path+'time_data.csv', sep='|', dtype={
            'SKU_ID': object,
            'DATE': object,
            'DEMAND': float,
            'INVENTORY': float,
            'SALES': float,
            'BACKORDER': float,
            'FORECAST': float,
            'ALTERNATIVE_FORECAST': float
        })
    
    prod_data = pd.read_csv(data_path+'prod_data.csv', sep='|', dtype={
        'SKU_ID': object,
        'LEAD_TIME_DAYS': int,
        'UNIT_COST': float,
        'PRICE': float,
        'REPLENISHMENT_PERIOD': int,
        'MINIMUM_LOT': float,
        'MAX_DAYS_OF_INVENTORY' : float,
        'MULT_LOT': float,
        'PREMIUM_SKU': bool,
        'IOO_UNIT_COST': float,
        'UNITS_PER_PALLET': int,
        'GROUP': str
    })
    
    # Creating the SKU list
    sku_list = []
    for sku_id in prod_data.SKU_ID.values:
        sku_list.append({'label': sku_id, 'value': sku_id})
    
    return sku_list, sku_list[0]['value']

# Callback: SKU + RP => TRADE-OFF GRAPH + TRADE-OFF TABLE + LT + UC + REAL PERFORMANCE FOR SKU
@app.callback(
    [Output('tradeoff-graph', 'figure'),
    Output("tradeoff-table", "data"),
    Output('tradeoff-table', 'columns'),
    Output('lead-time-display', 'children'),
    Output('unit-cost-display', 'children'),
    Output('real-avg-inventory-result', 'children'),
    Output('real-backorder-result', 'children')],
    [Input('sku-dropdown', 'value'),
    Input('sku-dropdown', 'options')],
    prevent_initial_call=True
)
def update_tradeoff_graph_and_table_and_lead_time(sku_id, _):

    # Getting SKU data
    sku_time_data = time_data[time_data.SKU_ID==sku_id]
    demand = sku_time_data.DEMAND.values
    inventory_history = sku_time_data.INVENTORY.values

    sku_prod_data = prod_data[prod_data.SKU_ID==sku_id]
    lead_time = sku_prod_data.LEAD_TIME_DAYS.values[0]
    unit_cost = sku_prod_data.UNIT_COST.values[0]
    minimum_lot = sku_prod_data.MINIMUM_LOT.values[0]
    multiple_lot = sku_prod_data.MULT_LOT.values[0]
    replenishment_period_target = sku_prod_data.REPLENISHMENT_PERIOD.values[0]
    review_period = sku_prod_data.REVIEW_PERIOD.values[0]

    if backorder_as_input:
        backorder_history = sku_time_data.BACKORDER.values
        sales_history = np.zeros(1)
    else:
        sales_history = sku_time_data.SALES.values
        backorder_history = np.zeros(1)

    if forecast_as_input:
        forecast = sku_time_data.FORECAST.values
    else:
        forecast = np.zeros(1)

    if alternative_forecast_as_input:
        alternative_forecast = sku_time_data.ALTERNATIVE_FORECAST.values
    else:
        alternative_forecast = np.zeros(1)

    # Creating min-max list
    min_max_list = create_min_max_list(demand, replenishment_period_target, lead_time, days_of_stock_increments, review_period)

    # Creating the trade-off curve
    tradeoff_curve_data = tradeoff_curve_calcs(min_max_list, demand, lead_time, unit_cost, inventory_history, sales_history, backorder_history, forecast, alternative_forecast, minimum_lot, multiple_lot, review_period, periods_for_agg_metrics, lead_time_multiplier)

    # Creating the trade-off curve with alternative forecast
    if alternative_forecast_as_input:
        alternative_tradeoff_curve_data = tradeoff_curve_calcs(min_max_list, demand, lead_time, unit_cost, inventory_history, sales_history, backorder_history, alternative_forecast, alternative_forecast, minimum_lot, multiple_lot, review_period, periods_for_agg_metrics, lead_time_multiplier)

    # Creating the trade-off table
    tradeoff_results = np.concatenate((tradeoff_curve_data['new_min_max_list'], tradeoff_curve_data['points']), axis=1)
    tradeoff_table = pd.DataFrame(tradeoff_results, columns=[min_text, max_text, avg_inventory_investment_text_1, backorder_text_1])
    tradeoff_table[backorder_text_1] = tradeoff_table[backorder_text_1].apply(lambda x: round(x*backorder_metric_multiplier,2))
    tradeoff_table[avg_inventory_investment_text_1] = tradeoff_table[avg_inventory_investment_text_1].apply(lambda x: round(x,2))
    
    if not integer_demand:
        tradeoff_table[min_text] = tradeoff_table[min_text].apply(lambda x: round(x,4))
        tradeoff_table[max_text] = tradeoff_table[max_text].apply(lambda x: round(x,4))

    # Real performance for SKU - String outputs
    real_avg_inventory_string = "{} {:,.2f}".format(avg_inventory_investment_text_2, tradeoff_curve_data['real_point'][0,0])
    real_backorder_string = backorder_text_2 + str(round(tradeoff_curve_data['real_point'][0,1]*backorder_metric_multiplier,2)) + backorder_metric_unit_text_2

    # Real performance for SKU - Backorder EOM
    if display_backorder_eom:
        sku_time_data_copy = sku_time_data[['DATE','BACKORDER','DEMAND']].copy()
        sku_time_data_copy['YEAR_MONTH'] = sku_time_data_copy.DATE.apply(lambda x: x[:7])
        sku_time_data_copy = sku_time_data_copy.groupby(by='YEAR_MONTH').agg({
            'BACKORDER': 'last',
            'DEMAND': 'sum'
        })
        sku_time_data_copy = sku_time_data_copy.tail(int(np.ceil(periods_for_agg_metrics/30)))
        real_backorder_eom = sku_time_data_copy.BACKORDER.sum() / sku_time_data_copy.DEMAND.sum()
        real_backorder_string += ' (' + str(round(real_backorder_eom*100,2)) + '% '+eom_text+')'

    # Dash graph definition
    y_axis_upper_limit = max(np.max(tradeoff_curve_data['points'][:,1]*backorder_metric_multiplier), np.max(tradeoff_curve_data['real_point'][:,1]*backorder_metric_multiplier), backorder_metric_multiplier) if allow_backorder_above_1 else backorder_metric_multiplier
    tradeoff_graph_dict = {
        'data': [{
            'x': tradeoff_curve_data['points'][:,0],
            'y': tradeoff_curve_data['points'][:,1]*backorder_metric_multiplier,
            'mode': 'markers',
            'name': simulations_label_text
        },
        {
            'x': tradeoff_curve_data['curve_fit'][:,0],
            'y': tradeoff_curve_data['curve_fit'][:,1]*backorder_metric_multiplier,
            'mode': 'lines',
            'marker': {'color': 'red'},
            'name': fit_label_text
        },
        {
            'x': tradeoff_curve_data['real_point'][:,0],
            'y': tradeoff_curve_data['real_point'][:,1]*backorder_metric_multiplier,
            'mode': 'markers',
            'marker': {'size': 10, 'color': 'brown'},
            'name': real_label_text
        }],
        'layout': {
            'margin': {'l': 40, 'r': 0, 't': 20, 'b': 30},
            'xaxis': {'title': avg_inventory_investment_text_1},
            'yaxis': {'title': backorder_text_1, 'range': [0, y_axis_upper_limit]},
            'hovermode': 'closest',
            #'clickmode': 'event+select'
        }
    }

    if alternative_forecast_as_input:
        tradeoff_graph_dict['data'].extend([{
            'x': alternative_tradeoff_curve_data['points'][:,0],
            'y': alternative_tradeoff_curve_data['points'][:,1]*backorder_metric_multiplier,
            'mode': 'markers',
            'marker': {'color': 'black'},
            'name': simulations_alt_label_text
        },
        {
            'x': alternative_tradeoff_curve_data['curve_fit'][:,0],
            'y': alternative_tradeoff_curve_data['curve_fit'][:,1]*backorder_metric_multiplier,
            'mode': 'lines',
            'marker': {'color': 'green'},
            'name': fit_alt_label_text
        }])

    return (
        tradeoff_graph_dict,
        tradeoff_table.to_dict('records'),
        [{"name": i, "id": i} for i in tradeoff_table.columns],
        lead_time_text + str(lead_time) + ' ' + days_text,
        "{} {:,.2f}".format(unit_cost_text, unit_cost),
        real_avg_inventory_string,
        real_backorder_string
    )

# Callback: SKU + MIN + MAX => SIMULATION GRAPH + SIMULATION RESULTS
@app.callback(
    [Output('simulation-graph', 'figure'),
    Output('backorder-result', 'children'),
    Output('avg-inventory-result', 'children'),
    Output('download-graph-data-csv-link', 'href')],
    [Input('sku-dropdown', 'value'),
    Input('min-input', 'value'),
    Input('max-input', 'value')],
    prevent_initial_call=True
)
def update_simulation_graph_and_results(sku_id, min_inventory, max_inventory):

    if sku_id is None:
        return None, None, None, None
    
    # Getting SKU data
    sku_time_data = time_data[time_data.SKU_ID==sku_id]
    demand = sku_time_data.DEMAND.values
    dates = sku_time_data.DATE.values
    inventory_history = sku_time_data.INVENTORY.values

    sku_prod_data = prod_data[prod_data.SKU_ID==sku_id]
    lead_time = sku_prod_data.LEAD_TIME_DAYS.values[0]
    unit_cost = sku_prod_data.UNIT_COST.values[0]
    minimum_lot = sku_prod_data.MINIMUM_LOT.values[0]
    multiple_lot = sku_prod_data.MULT_LOT.values[0]
    review_period = sku_prod_data.REVIEW_PERIOD.values[0]

    if backorder_as_input:
        backorder_history = sku_time_data.BACKORDER.values
        sales_history = np.zeros(1)
    else:
        sales_history = sku_time_data.SALES.values
        backorder_history = np.zeros(1)

    if forecast_as_input:
        forecast = sku_time_data.FORECAST.values
    else:
        forecast = np.zeros(1)

    if adjust_high_forecasts:
        alternative_forecast = sku_time_data.ALTERNATIVE_FORECAST.values
    else:
        alternative_forecast = np.zeros(1)

    # Simulation
    inventory_bod, inventory_eod, in_transit_bod, in_transit_eod, backorder_bod, backorder_eod, backorder_new, orders, receipts, shipments = min_max_simulation(
        min_inventory, max_inventory, demand, lead_time, forecast, alternative_forecast, minimum_lot, multiple_lot, days_of_stock_increments, review_period, lead_time_multiplier
    )

    # Results
    avg_inventory_investment = inventory_eod[-periods_for_agg_metrics:].mean() * unit_cost
    if lost_sale_bool or not use_new_backorder_metric:
        backorder_result = backorder_eod[-periods_for_agg_metrics:].sum() / demand[-periods_for_agg_metrics:].sum()
    else:
        backorder_result = (backorder_eod[-periods_for_agg_metrics:]>0).sum() / backorder_eod[-periods_for_agg_metrics:].shape[0]

    # Simulation results for SKU - String outputs
    avg_inventory_string = "{} {:,.2f}".format(avg_inventory_investment_text_2, avg_inventory_investment)
    backorder_string = backorder_text_2 + str(round(backorder_result*backorder_metric_multiplier,2)) + backorder_metric_unit_text_2

    # Simulation results for SKU - Backorder EOM
    if display_backorder_eom:
        sku_time_data_copy = sku_time_data[['DATE','DEMAND']].copy()
        sku_time_data_copy['BACKORDER'] = backorder_eod
        sku_time_data_copy['YEAR_MONTH'] = sku_time_data_copy.DATE.apply(lambda x: x[:7])
        sku_time_data_copy = sku_time_data_copy.groupby(by='YEAR_MONTH').agg({
            'BACKORDER': 'last',
            'DEMAND': 'sum'
        })
        sku_time_data_copy = sku_time_data_copy.tail(int(np.ceil(periods_for_agg_metrics/30)))
        backorder_eom = sku_time_data_copy.BACKORDER.sum() / sku_time_data_copy.DEMAND.sum()
        backorder_string += ' (' + str(round(backorder_eom*100,2)) + '% '+eom_text+')'

    # Dash graph definition
    simulation_graph_dict = {
        'data': [{
            'x': dates,
            'y': inventory_eod,
            'fill': 'tozeroy',
            'name': ioh_eod_label_text
        },
        {
            'x': dates,
            'y': backorder_eod,
            'fill': 'tozeroy',
            'name': backorder_eod_label_text
        },
        {
            'x': dates,
            'y': demand,
            'fill': 'tozeroy',
            'name': demand_label_text
        },
        {
            'x': dates,
            'y': shipments,
            'fill': 'tozeroy',
            'name': shipments_label_text
        },
        {
            'x': dates,
            'y': orders,
            'fill': 'tozeroy',
            'name': orders_label_text
        },
        {
            'x': dates,
            'y': inventory_history,
            'fill': 'tozeroy',
            'name': inventory_history_label_text
        },
        {
            'x': dates,
            'y': backorder_history if backorder_as_input else sales_history,
            'fill': 'tozeroy',
            'name': backorder_history_label_text
        },
        {
            'x': dates,
            'y': in_transit_eod,
            'fill': 'tozeroy',
            'name': ioo_eod_label_text
        },
        {
            'x': dates,
            'y': inventory_eod + in_transit_eod - backorder_eod,
            'fill': 'tozeroy',
            'name': ip_eod_label_text
        }
        ],
        'layout': {
            'margin': {'l': 40, 'r': 0, 't': 20, 'b': 30},
            'legend': {'orientation': 'h'},
            'shapes': [{
                'type': 'rect',
                'xref': 'x',
                'yref': 'paper',
                'x0': dates[0],
                'y0': 0,
                'x1': dates[-periods_for_agg_metrics:][0],
                'y1': 1,
                'fillcolor': 'LightSalmon',
                'opacity': 0.5,
                'layer': 'below',
                'line': {'width': 0}
            }]
        }
    }

    if forecast_as_input:
        simulation_graph_dict['data'].append({
            'x': dates,
            'y': forecast,
            'fill': 'tozeroy',
            'name': forecast_label_text
        })

    # Exporting simulation graph data
    graph_data_keys = ['SKU_ID','DATE'] + [series['name'] for series in simulation_graph_dict['data']]
    graph_data_values = [np.full(dates.shape, sku_id), dates] + [series['y'] for series in simulation_graph_dict['data']]
    graph_data_dict = dict(zip(graph_data_keys, graph_data_values))
    graph_data_df = pd.DataFrame(graph_data_dict)
    graph_data_csv_string = graph_data_df.to_csv(index=False, encoding='utf-8', sep='|')
    graph_data_csv_string = "data:text/csv;charset=utf-8," + urllib.parse.quote(graph_data_csv_string)

    return simulation_graph_dict, backorder_string, avg_inventory_string, graph_data_csv_string

# Callback: TRADE-OFF TABLE => MIN + MAX
@app.callback(
    [Output('min-input', 'value'),
    Output('max-input', 'value')],
    [Input('tradeoff-table', 'data'),
    Input('tradeoff-table', 'end_cell')],
    prevent_initial_call=True
)
def update_min_max_inputs(data, end_cell):
    
    if end_cell is None:
        return 0, 0

    row = data[end_cell['row']]

    return row[min_text], row[max_text]

## Group Callbacks
for sku_group_index in (range(len(group_list)) if group_as_input else ['']):
    
    # Callback (Whole View): RP => TRADE-OFF GRAPH + TRADE-OFF TABLE + MEMORY STORE (SKU DATA, BETAS)
    @app.callback(
        [Output('tradeoff-graph-whole-view{}'.format(sku_group_index), 'figure'),
        Output("tradeoff-table-whole-view{}".format(sku_group_index), "data"),
        Output('tradeoff-table-whole-view{}'.format(sku_group_index), 'columns'),
        Output('memory-store{}'.format(sku_group_index), 'data'),
        Output('real-comb-inventory-display{}'.format(sku_group_index), 'children'),
        Output('real-comb-backorder-display{}'.format(sku_group_index), 'children'),
        Output('real-max-comb-inventory-display{}'.format(sku_group_index), 'children')],
        [Input('sku-dropdown', 'options')],
        [State('sku-group-store{}'.format(sku_group_index), 'data')],
        prevent_initial_call=True
    )
    def update_tradeoff_graph_and_table_and_betas_whole_view_wrapper_tmp(_, sku_group):
        return update_tradeoff_graph_and_table_and_betas_whole_view(_, sku_group)
    globals()['update_tradeoff_graph_and_table_and_betas_whole_view_wrapper{}'.format(sku_group_index)] = update_tradeoff_graph_and_table_and_betas_whole_view_wrapper_tmp
    del update_tradeoff_graph_and_table_and_betas_whole_view_wrapper_tmp

    # Callback (Whole View): MEMORY STORE + MAX INVESTMENT RATIO => SKU DRILL-DOWN TABLE
    @app.callback(
        [Output("sku-drilldown-table{}".format(sku_group_index), "data"),
        Output('sku-drilldown-table{}'.format(sku_group_index), 'columns')],
        [Input('max-investment-ratio-input{}'.format(sku_group_index), 'value'),
        Input('memory-store{}'.format(sku_group_index), 'data')],
        [State('sku-group-store{}'.format(sku_group_index), 'data')],
        prevent_initial_call=True
    )
    def update_sku_drilldown_whole_view_wrapper_tmp(max_investment_ratio, memory_store, sku_group):
        return update_sku_drilldown_whole_view(max_investment_ratio, memory_store, sku_group)
    globals()['update_sku_drilldown_whole_view_wrapper{}'.format(sku_group_index)] = update_sku_drilldown_whole_view_wrapper_tmp
    del update_sku_drilldown_whole_view_wrapper_tmp

    # Callback (Whole View): MEMORY STORE + SKU DRILL-DOWN TABLE => COMBINED RESULTS + ORDERS CSV
    @app.callback(
        [Output('comb-inventory-display{}'.format(sku_group_index), 'children'),
        Output('comb-ioo-display{}'.format(sku_group_index), 'children'),
        Output('comb-backorder-display{}'.format(sku_group_index), 'children'),
        Output('max-comb-inventory-display{}'.format(sku_group_index), 'children'),
        Output('download-orders-csv-link{}'.format(sku_group_index), 'href'),
        Output('download-results-csv-link{}'.format(sku_group_index), 'href'),
        Output('simulation-results-store{}'.format(sku_group_index), 'data')],
        [Input('sku-drilldown-table{}'.format(sku_group_index), 'data')],
        [State('memory-store{}'.format(sku_group_index), 'data'),
        State('sku-group-store{}'.format(sku_group_index), 'data')],
        prevent_initial_call=True
    )
    def update_whole_view_simulated_point_wrapper_tmp(sku_drilldown_data_list, memory_store, sku_group):
        return update_whole_view_simulated_point(sku_drilldown_data_list, memory_store, sku_group)
    globals()['update_whole_view_simulated_point_wrapper{}'.format(sku_group_index)] = update_whole_view_simulated_point_wrapper_tmp
    del update_whole_view_simulated_point_wrapper_tmp

    # Callback (Whole View): TRADE-OFF TABLE => MAX INVESTMENT RATIO
    @app.callback(
        Output('max-investment-ratio-input{}'.format(sku_group_index), 'value'),
        [Input('tradeoff-table-whole-view{}'.format(sku_group_index), 'data'),
        Input('tradeoff-table-whole-view{}'.format(sku_group_index), 'end_cell')],
        prevent_initial_call=True
    )
    def update_max_investment_ratio_input_wrapper_tmp(data, end_cell):
        return update_max_investment_ratio_input(data, end_cell)
    globals()['update_max_investment_ratio_input_wrapper{}'.format(sku_group_index)] = update_max_investment_ratio_input_wrapper_tmp
    del update_max_investment_ratio_input_wrapper_tmp

    # Callback (Whole View): SKU DRILL-DOWN TABLE => INVENTORY POLICY CSV
    @app.callback(
        Output('download-policy-csv-link{}'.format(sku_group_index), 'href'),
        Input('sku-drilldown-table{}'.format(sku_group_index), 'data'),
        prevent_initial_call=True
    )
    def update_download_link_wrapper_tmp(data_dict):
        return update_download_link(data_dict)
    globals()['update_download_link_wrapper{}'.format(sku_group_index)] = update_download_link_wrapper_tmp
    del update_download_link_wrapper_tmp

## Whole view aggregation callbacks
if group_as_input:
    
    # Callback (Whole View - Agg): GROUP SKU DRILL-DOWN TABLES => AGG SKU DRILL-DOWN TABLE
    @app.callback(  
        [Output("sku-drilldown-table", "data"),
        Output('sku-drilldown-table', 'columns')],
        [Input('sku-drilldown-table{}'.format(sku_group_index), 'data') for sku_group_index in range(len(group_list))],
        prevent_initial_call=True
    )
    def aggregate_group_sku_drilldown_tables(*sku_drilldown_data_lists):

        agg_sku_drilldown_table = pd.concat([pd.DataFrame(sku_drilldown_data_list) for sku_drilldown_data_list in sku_drilldown_data_lists])

        return (
            agg_sku_drilldown_table.to_dict('records'),
            [{"name": i, "id": i} for i in agg_sku_drilldown_table.columns]
        )
    
    # Callback (Whole View - Agg): GROUP REAL PERFORMANCE => AGG REAL PERFORMANCE
    @app.callback(  
        [Output('real-comb-inventory-display', 'children'),
        Output('real-comb-backorder-display', 'children'),
        Output('real-max-comb-inventory-display', 'children')],
        [Input('memory-store{}'.format(sku_group_index), 'data') for sku_group_index in range(len(group_list))],
        prevent_initial_call=True
    )
    def aggregate_group_real_performances(*memory_store_dicts):
        
        real_avg_inventory_investment_agg = sum([float(memory_store['real_avg_inventory_investment_agg']) for memory_store in memory_store_dicts])
        
        real_backorder_agg = sum([float(memory_store['real_backorder_agg']) * np.array(memory_store['total_demand_values']).astype(float).sum() for memory_store in memory_store_dicts])
        real_backorder_agg /= sum([np.array(memory_store['total_demand_values']).astype(float).sum() for memory_store in memory_store_dicts])

        real_max_combined_inventory = sum([float(memory_store['real_max_combined_inventory']) for memory_store in memory_store_dicts])

        # Real combined performance - String outputs
        real_avg_inventory_investment_agg_string = "{} {:,.2f}".format(combined_inventory_investment_text, real_avg_inventory_investment_agg)
        real_backorder_agg_string = combined_backorder_text + str(round(real_backorder_agg*backorder_metric_multiplier,2)) + backorder_metric_unit_text_2
        real_max_combined_inventory_string = "{} {:,.1f} {}".format(max_combined_inventory_text, real_max_combined_inventory, max_combined_inventory_units_text)

        return (
            real_avg_inventory_investment_agg_string,
            real_backorder_agg_string,
            real_max_combined_inventory_string
        )

    # Callback (Whole View - Agg): GROUP SIMULATION RESULTS => AGG SIMULATION RESULTS
    @app.callback(  
        [Output('comb-inventory-display', 'children'),
        Output('comb-ioo-display', 'children'),
        Output('comb-backorder-display', 'children'),
        Output('max-comb-inventory-display', 'children')],
        [Input('simulation-results-store{}'.format(sku_group_index), 'data') for sku_group_index in range(len(group_list))],
        prevent_initial_call=True
    )
    def aggregate_group_simulation_results(*results_store_dicts):

        results_store_dicts = [results_store for results_store in results_store_dicts if results_store is not None]
        
        combined_avg_inventory_investment = sum([float(results_store['combined_avg_inventory_investment']) for results_store in results_store_dicts])

        combined_avg_ioo_investment = sum([float(results_store['combined_avg_ioo_investment']) for results_store in results_store_dicts])

        combined_backorder = sum([float(results_store['combined_backorder']) * float(results_store['group_total_demand_value']) for results_store in results_store_dicts])
        combined_backorder /= sum([float(results_store['group_total_demand_value']) for results_store in results_store_dicts]) if len(results_store_dicts) > 0 else 1

        max_combined_inventory = sum([float(results_store['max_combined_inventory']) for results_store in results_store_dicts])
        
        # Simulation combined results - String outputs
        avg_inventory_investment_agg_string = "{} {:,.2f}".format(combined_inventory_investment_text, combined_avg_inventory_investment)
        avg_ioo_investment_agg_string = "{} {:,.2f}".format(combined_avg_ioo_text, combined_avg_ioo_investment)
        backorder_agg_string = combined_backorder_text + str(round(combined_backorder*backorder_metric_multiplier,2)) + backorder_metric_unit_text_2
        max_combined_inventory_string = "{} {:,.1f} {}".format(max_combined_inventory_text, max_combined_inventory, max_combined_inventory_units_text)

        return (
            avg_inventory_investment_agg_string,
            avg_ioo_investment_agg_string,
            backorder_agg_string,
            max_combined_inventory_string
        )

    # Callback (Whole View - Agg): SKU DRILL-DOWN TABLE => INVENTORY POLICY CSV
    @app.callback(
        Output('download-policy-csv-link', 'href'),
        Input('sku-drilldown-table', 'data'),
        prevent_initial_call=True
    )
    def update_download_link_wrapper(data_dict):
        return update_download_link(data_dict)

### APP CALLBACKS - END ###


def open_browser():
    webbrowser.open_new('http://127.0.0.1:8050/')

if __name__ == '__main__':
    Timer(1, open_browser).start()
    app.run_server()