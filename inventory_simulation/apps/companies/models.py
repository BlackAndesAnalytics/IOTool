from django.db import models

from inventory_simulation.common.models import TimeStampedModel
from django.utils.translation import ugettext_lazy as _

from .managers import (
    ProductManager,
    ProductParametersManager,
    ProductSaleManager,
    SimulationParametersManager,
    ProductForecastManager,
)


class Company(TimeStampedModel):
    """
	Company Model
	"""

    name = models.CharField(_("Name"), max_length=254, blank=False, null=False)

    description = models.CharField(
        _("Description"), max_length=254, blank=True, null=True
    )

    is_active = models.BooleanField(
        _("active"), default=True, help_text=_("*Visible to users.")
    )

    objects = models.Manager()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["name"], name="unique_company_name")
        ]
        verbose_name_plural = "companies"
        ordering = [
            "name",
        ]
        indexes = [
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return self.name


class Product(TimeStampedModel):
    """
	Company product
	"""

    code = models.CharField(
        _("code"), max_length=50, blank=False, null=False
    )
    
    description = models.CharField(
        _("Description"), max_length=254, blank=True, null=True
    )
    is_active = models.BooleanField(
        _("active"), default=True, help_text=_("*Visible to users.")
    )
    company = models.ForeignKey(
        Company, on_delete=models.PROTECT, related_name="products"
    )

    objects = ProductManager()

    class Meta:
        unique_together = ("code", "company")
        verbose_name_plural = "products"
        ordering = ["code", "company"]
        indexes = [
            models.Index(fields=["code", "company"]),
        ]

    def __str__(self):
        return self.description


class ProductSale(TimeStampedModel):
    """
	Product sales
	"""

    company = models.ForeignKey(
        Company, on_delete=models.PROTECT, related_name="product_sales"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="sales")
    
    quantity = models.DecimalField(
        _("Quantity"), max_digits=10, decimal_places=2, blank=False, null=False
    )
    date = models.DateField(
        _("Date of Sale"), auto_now=False, auto_now_add=False, blank=False, null=False
    )

    objects = ProductSaleManager()

    class Meta:
        verbose_name_plural = "products_sales"
        ordering = ["product", "company"]
        indexes = [
            models.Index(fields=["product", "company"]),
        ]

    def __str__(self):
        return f"{self.company}-{self.product}-{self.quantity}-{self.date}"


class ProductForecast(TimeStampedModel):
    """
	Product forecast
	"""

    company = models.ForeignKey(
        Company, on_delete=models.PROTECT, related_name="product_forecast"
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="forecast")
    forecast = models.DecimalField(
        _("Forecast"), max_digits=10, decimal_places=2, blank=False, null=False
    )
    date = models.DateField(
        _("Date of Sale"), auto_now=False, auto_now_add=False, blank=False, null=False
    )

    objects = ProductForecastManager()

    class Meta:
        verbose_name_plural = "products_forecast"
        ordering = ["product", "company"]
        indexes = [
            models.Index(fields=["product", "company"]),
        ]

    def __str__(self):
        return f"{self.company}-{self.product}-{self.forecast}-{self.date}"


class ProductPlanningParameters(TimeStampedModel):
    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="product_planning_parameters",
        blank=False,
        null=False,
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="planning_parameters",
        blank=False,
        null=False,
    )
    lead_time = models.DecimalField(
        _("Lead Time Days"),max_digits=10, decimal_places=2, blank=False, null=False
    )

    lead_time_std = models.DecimalField(
        _("Lead Time Std"),max_digits=10, decimal_places=2, blank=False, null=False
    )

    lot_size_multiple = models.DecimalField(
        _("Lot Size Multiple"), max_digits=10, decimal_places=2, blank=False, null=False
    )

    review_period_days = models.PositiveIntegerField(
        _("Review Period Days"), blank=False, null=False
    )
    volume = models.DecimalField(
        _("Volume"), max_digits=10, decimal_places=2, blank=False, null=False
    )

    fixed_stock = models.PositiveIntegerField(
        _("Fixed Stock"), blank=True, null=True
    )

    current_days_of_supply = models.PositiveIntegerField(
        _("Current Days of Supply"), blank=True, null=True
    )

    current_service_level = models.DecimalField(
        _("Current Service Level"), max_digits=10, decimal_places=5, blank=True, null=True)


    @property
    def warm_up_days(self) -> int:
        return self.lead_time + self.review_period_days

    @property
    def default_lead_time(self) -> int:
        return self.lead_time

    class Meta:
        unique_together = ("product", "company")
        verbose_name_plural = "Product Planning Parameters"
        ordering = ["company", "product"]
        indexes = [
            models.Index(fields=["product", "company"]),
        ]

    def __str__(self):
        return f"{self.company}-{self.product}-{self.id}"


class ProductFinancialParameters(TimeStampedModel):
    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="product_financial_parameters",
        blank=False,
        null=False,
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="financial_parameters",
        blank=False,
        null=False,
    )
    unit_cost = models.DecimalField(
        _("Unit cost"), max_digits=10, decimal_places=2, blank=False, null=False
    )
    selling_price = models.DecimalField(
        _("Selling Price"), max_digits=10, decimal_places=2, blank=False, null=False
    )

    class Meta:
        unique_together = ("product", "company")
        verbose_name_plural = "Product Financial Parameters"
        ordering = ["company", "product"]
        indexes = [
            models.Index(fields=["product", "company"]),
        ]

    def __str__(self):
        return f"{self.company}-{self.product}-{self.id}"


# class ProductSimulationParameters(TimeStampedModel):
#     company = models.ForeignKey(
#         Company,
#         on_delete=models.PROTECT,
#         related_name="product_simulation_parameters",
#         blank=False,
#         null=False,
#     )
#     product = models.ForeignKey(
#         Product,
#         on_delete=models.PROTECT,
#         related_name="simulation_parameters",
#         blank=False,
#         null=False,
#     )
#     min_simulation_days = models.PositiveIntegerField(
#         _("Min Simulation Days"), blank=False, null=False
#     )
#     min_percentage_of_max_for_day = models.DecimalField(
#         _("Min % of Max For Day 1"),
#         max_digits=10,
#         decimal_places=5,
#         blank=False,
#         null=False,
#     )

#     class Meta:
#         unique_together = ("product", "company")
#         verbose_name_plural = "Product Simulation Parameters"
#         ordering = ["company", "product"]
#         indexes = [
#             models.Index(fields=["product", "company"]),
#         ]

#     def __str__(self):
#         return f"{self.company}-{self.product}-{self.id}"


class SimulationParameters(TimeStampedModel):
    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="simulation_parameters",
        blank=False,
        null=False,
    )
    simulation_index = models.PositiveIntegerField(
        _("Simulation Index"), blank=False, null=False
    )
    days_of_supply = models.PositiveIntegerField(
        _("Days of Supply"), blank=True, null=False
    )
    service_level = models.DecimalField(
        _("Service Level"), max_digits=10, decimal_places=5, blank=True, null=True
    )

    objects = SimulationParametersManager()

    class Meta:
        unique_together = ("simulation_index", "company")
        verbose_name_plural = "Simulation Parameters"
        ordering = ["simulation_index", "company"]
        indexes = [
            models.Index(fields=["simulation_index", "company"]),
        ]

    def __str__(self):
        return f"{self.company}-{self.simulation_index}"


class ProductParameters(Product):
    objects = ProductParametersManager()

    class Meta:
        managed = False
        proxy = True
