import functools

import numpy as np


class ForecastUnit:
    forecast: []

    def __init__(self, forecast_units):
        self.forecast = np.array(forecast_units)

    @functools.lru_cache(maxsize=2000)
    def avg(self, start, end):
        return self.forecast[start:end].mean()

    @functools.lru_cache(maxsize=2000)
    def fc(self, start, end):
        return self.forecast[start:end].sum().item()

    @functools.lru_cache(maxsize=2000)
    def sd(self, start, end):
        return np.std(self.forecast[start:end])
