
from django.db import models

from inventory_simulation.common.models import TimeStampedModel
from django.utils.translation import ugettext_lazy as _

from companies.models import Product, Company


class OptimizationResult(TimeStampedModel):
    company = models.ForeignKey(Company, on_delete=models.PROTECT, 
                related_name="optimization_company")

    classification = models.CharField(max_length=25, blank=False, null=False)

    safety_stock = models.CharField(max_length=25, blank=False, null=False)
    stock_policy = models.CharField(max_length=25, blank=False, null=False)

    x_axis = models.CharField(max_length=25, blank=False, null=False)
    y_axis = models.CharField(max_length=25, blank=False, null=False)

    x_value = models.DecimalField(max_digits=20,decimal_places=5, blank=False, null=False)
    y_value = models.DecimalField(max_digits=20,decimal_places=5, blank=False, null=False)
    


class OptimizationCombination(TimeStampedModel):

    opt_result = models.ForeignKey(OptimizationResult, on_delete=models.CASCADE,    
                related_name="opt_id")

    product = models.ForeignKey(Product, related_name="opt_product", on_delete=models.PROTECT)

    sim_index = models.IntegerField(blank=False, null=False)

class SimulationResult(TimeStampedModel):
    
    company = models.ForeignKey(Company, on_delete=models.PROTECT, 
            related_name="sim_result_company")

    product = models.ForeignKey(Product, on_delete=models.PROTECT, 
            related_name="sim_result_product")
    
    safety_stock = models.CharField(
        _("Safety Stock"), max_length=50, blank=False, null=False)

    stock_policy = models.CharField(
        _("Stock Policy"), max_length=50, blank=False, null=False)

    index = models.PositiveIntegerField(
        _("Simulation Index"), blank=False, null=False)

    day = models.PositiveIntegerField(
        _("Simulation Day"), blank=False, null=False)

    first_day = models.PositiveIntegerField(
        _("First Day"), blank=False, null=False)

    date = models.DateField(
        _("Simulation Date"), blank=False, null=False)

    demand = models.DecimalField(
        _("Required Units"), max_digits=20, decimal_places=5, blank=False, null=False)
    
    forecast = models.DecimalField(
        _("Forecast Units"), max_digits=20, decimal_places=5, blank=False, null=False)

    inventory = models.DecimalField(
        _("Inventory Units"), max_digits=20, decimal_places=5, blank=False, null=False)

    backorder = models.DecimalField(
        _("Backorder Units"), max_digits=20, decimal_places=5, blank=False, null=False)

    class Meta:
        verbose_name_plural = "sim_results"
        ordering = ["product", "company"]
        indexes = [
            models.Index(fields=["product", "company"]),
        ]


class SimulationSummary(TimeStampedModel):
    """
    Save simulation results
    """

    company = models.ForeignKey(Company, on_delete=models.PROTECT, 
            related_name="sim_summary_company")

    product = models.ForeignKey(Product, on_delete=models.PROTECT, 
            related_name="sim_summary_product")
    
    safety_stock = models.CharField(
        _("Safety Stock"), max_length=50, blank=False, null=False)

    stock_policy = models.CharField(
        _("Stock Policy"), max_length=50, blank=False, null=False)

    simulation_index = models.PositiveIntegerField(
        _("Simulation Index"), blank=False, null=False)
    
    simulation_param = models.DecimalField(
        _("Service Level"), max_digits=20, decimal_places=5, blank=False, null=False)

    avg_demand = models.DecimalField(
        _("Average Demand"), max_digits=20, decimal_places=5, blank=False, null=False)
    
    avg_demand_usd = models.DecimalField(
        _("Average Demand USD"), max_digits=20, decimal_places=5, blank=False, null=False)

    avg_demand_m3 = models.DecimalField(
        _("Average Demand m3"), max_digits=20, decimal_places=5, blank=False, null=False)
    

    avg_inventory = models.DecimalField(
        _("Average Inventory"), max_digits=20, decimal_places=5, blank=False, null=False)
    
    avg_inventory_usd = models.DecimalField(
        _("Average Inventory USD"), max_digits=20, decimal_places=5, blank=False, null=False)

    avg_inventory_m3 = models.DecimalField(
        _("Average Inventory m3"), max_digits=20, decimal_places=5, blank=False, null=False)


    avg_back_orders = models.DecimalField(
        _("Average Backorders"), max_digits=20, decimal_places=5, blank=False, null=False)

    avg_lost_sales = models.DecimalField(
        _("Average Lost Sales"), max_digits=20, decimal_places=5, blank=False, null=False)

    max_inventory = models.DecimalField(
        _("Max Inventory"), max_digits=20, decimal_places=5, blank=False, null=False)

    max_inventory_usd = models.DecimalField(
        _("Max Inventory USD"), max_digits=20, decimal_places=5, blank=False, null=False)

    max_inventory_m3 = models.DecimalField(
        _("Max Inventory m3"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_inventory = models.DecimalField(
        _("Total Inventory"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_sales = models.DecimalField(
        _("Total Sales"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_sales_usd = models.DecimalField(
        _("Total Sales USD"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_demand = models.DecimalField(
        _("Total Demand"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_demand_usd = models.DecimalField(
        _("Total Demand USD"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_shipments = models.DecimalField(
        _("Total Shipments"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_shipments_usd = models.DecimalField(
        _("Total Shipments USD"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_lost_sales = models.DecimalField(
        _("Total Lost Sales"), max_digits=20, decimal_places=5, blank=False, null=False)

    total_lost_sales_usd = models.DecimalField(
        _("Total Lost Sales USD"), max_digits=20, decimal_places=5, blank=False, null=False)

    fillrate = models.DecimalField(
        _("Fill Rate"),max_digits=20, decimal_places=5, blank=False, null=False)

    stockout = models.DecimalField(
        _("Stockout"), max_digits=20, decimal_places=5, blank=False, null=False)

    class Meta:
        verbose_name_plural = "sim_summary"
        ordering = ["product", "company"]
        indexes = [
            models.Index(fields=["product", "company"]),
        ]




