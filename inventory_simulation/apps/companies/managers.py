from dataclasses import dataclass
from typing import Dict, List
import pandas as pd
from django.db import models
from django.db.models import F, Sum


class ProductManager(models.Manager):

    def active(self, **kwargs):
        return (
            super(ProductManager, self)
            .get_queryset()
            .filter(is_active=True, **kwargs)
            .order_by("description")
        )

@dataclass
class ProductParams:
    company_id: int
    id: int
    code: str
    leadtime: float
    leadtime_std: float
    lot_size_multiple: int
    review_period_days: int
    volume: int
    fixed_stock: int
    current_days_of_supply: int
    current_service_level: int
    unit_cost: float
    selling_price: float

    @property
    def lead_time(self) -> float:
        return self.leadtime
    
    @property
    def lead_time_std(self) -> float:
        return self.leadtime_std

    @property
    def warm_up_days(self) -> float:
        return self.leadtime + self.review_period_days

    # TODO: need more info

    @property
    def min_simulation_days(self) -> float:
        return 300

    @property
    def forecast_days(self) -> int:
        return 16

    @property
    def backlog_defection(self) -> float:
        return 100.0


class ProductParametersManager(models.Manager):
    """
	Manager for product parameters
	"""

    def all(self, **kwargs):
        return (
            super(ProductParametersManager, self)
            .get_queryset()
            .filter(**kwargs)
            .prefetch_related("planning_parameters", "financial_parameters", "company")
        )

    def get(self, **kwargs: Dict) -> ProductParams:
        product = (
            super(ProductParametersManager, self)
            .get_queryset()
            .filter(**kwargs)
            .prefetch_related(
                "planning_parameters",
                "financial_parameters",
                "company",
            )
        ).values(
            "company_id",
            "id",
            "code",
            leadtime=F("planning_parameters__lead_time"),
            leadtime_std = F("planning_parameters__lead_time_std"),
            lot_size_multiple=F("planning_parameters__lot_size_multiple"),
            review_period_days=F("planning_parameters__review_period_days"),
            volume=F("planning_parameters__volume"),
            fixed_stock=F("planning_parameters__fixed_stock"),
            current_days_of_supply=F("planning_parameters__current_days_of_supply"),
            current_service_level=F("planning_parameters__current_service_level"),
            unit_cost=F("financial_parameters__unit_cost"),
            selling_price=F("financial_parameters__selling_price"))[:1]
            
        if len(product) == 0:
            raise Exception(f"Product not found. {kwargs}")
        
        return ProductParams(**product.first())



@dataclass(frozen=True)
class ProductSales:
    __slots__ = ["total_quantity", "sales"]
    total_quantity: float
    sales: List

@dataclass(frozen=True)
class ProductSale:
    date: str
    quantity: float

class ProductSaleManager(models.Manager):
    """
    Manager for product sale
    """

    def sales(self, **kwargs) -> ProductSales:
        sales = (
            super(ProductSaleManager, self).get_queryset().filter(**kwargs)
        ).order_by('date').values("date", "quantity")


        #ordering and filling missing dates with zero
        sales_df = pd.DataFrame(sales)
        sales_df = sales_df.set_index(pd.DatetimeIndex(sales_df.date)).drop('date',axis=1)
        sales_dict = sales_df.asfreq('D').fillna(0).reset_index().to_dict('records')

        return ProductSales(
            total_quantity=sales.aggregate(total_quantity=Sum("quantity")).get(
                "total_quantity", 0
            )
            or 0,
            sales=[ProductSale(sale["date"], sale["quantity"]) for sale in sales_dict],
        )

@dataclass(frozen=True)
class ProductForecasts:
    __slots__ = ["total_forecast", "forecasts"]
    total_forecast: float
    forecasts: List

@dataclass(frozen=True)
class ProductForecast:
    date: str
    forecast: float

class ProductForecastManager(models.Manager):
    """
    Manager for product forecast
    """

    def forecasts(self, **kwargs) -> ProductForecasts:
        forecasts = (
            super(ProductForecastManager, self).get_queryset().filter(**kwargs)
        ).order_by('date').values("date", "forecast")

        #ordering and filling missing dates with zero
        forecasts_df = pd.DataFrame(forecasts)
        forecasts_df = forecasts_df.set_index(pd.DatetimeIndex(forecasts_df.date)).drop('date',axis=1)
        forecasts_dict = forecasts_df.asfreq('D').fillna(0).reset_index().to_dict('records')

        return ProductForecasts(
            total_forecast=forecasts.aggregate(total_forecast=Sum("forecast")).get(
                "total_forecast", 0) or 0,
            forecasts=[ProductForecast(forecast["date"], forecast["forecast"]) for forecast in forecasts_dict])



@dataclass(frozen=True)
class SimulationParam:
    index: int
    value: float


class SimulationParametersManager(models.Manager):
    """
	Manger for simulation parameter
	"""

    def filter_company_params(self, column: str, **kwargs) -> List:
        params = (
            super(SimulationParametersManager, self).get_queryset().filter(**kwargs)
        ).values("simulation_index", column)

        return [
            SimulationParam(param["simulation_index"], param[column])
            for param in params
        ]
