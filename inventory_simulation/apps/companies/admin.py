from django.contrib import admin

from .models import (
    Company,
    Product,
    ProductSale,
    ProductParameters,
    SimulationParameters,
    ProductFinancialParameters,
    ProductPlanningParameters,
    # ProductSimulationParameters,
)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    search_fields = ("name",)
    list_display = ("id", "name", "is_active", "created_at")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    search_fields = ("code", "description", "company__name")
    list_display = ("id", "description", "code", "company", "is_active", "created_at")
    list_filter = ("company__name", "is_active")


@admin.register(ProductSale)
class ProductSaleAdmin(admin.ModelAdmin):
    search_fields = ("product__description", "product__code", "date", "company__name")
    list_display = ("id", "product", "company", "quantity", "date", "created_at")
    list_filter = ("company__name", "product__description", "date")


@admin.register(ProductParameters)
class ProductParametersAdmin(admin.ModelAdmin):
    list_display = ("description", "code", "company")
    list_filter = ("company__name", "description")

    def queryset(self, request):
        return self.model.objects.all()


# @admin.register(SimulationParameters)
class SimulationParametersAdmin(admin.ModelAdmin):
    search_fields = (
        "simulation_index",
        "days_of_supply",
        "service_level",
        "company__name",
    )
    list_display = (
        "simulation_index",
        "days_of_supply",
        "service_level",
        "company",
        "created_at",
    )
    list_filter = ("company__name",)


admin.site.register(SimulationParameters, SimulationParametersAdmin)


class ProductFinancialParametersAdmin(admin.ModelAdmin):
    pass


admin.site.register(ProductFinancialParameters, ProductFinancialParametersAdmin)


class ProductPlanningParametersAdmin(admin.ModelAdmin):
    pass


admin.site.register(ProductPlanningParameters, ProductPlanningParametersAdmin)


# class ProductSimulationParametersAdmin(admin.ModelAdmin):
#     pass


# admin.site.register(ProductSimulationParameters, ProductSimulationParametersAdmin)
