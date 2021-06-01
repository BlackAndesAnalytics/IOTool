import functools

import numpy as np


class RequiredUnit:
    units: []

    def __init__(self, required_units):
        self.units = np.array(required_units)

    @functools.lru_cache(maxsize=2000)
    def avg(self, start, end):
        return self.units[start:end].mean()

    @functools.lru_cache(maxsize=2000)
    def sd(self, start, end):
        return np.std(self.units[start:end])

    @functools.lru_cache(maxsize=2000)
    def first_day(self,min_percentage):
        threshold = self.units.max() * min_percentage
        first_day = 0
        for day in range(len(self.units)):
            if self.units[day] >= threshold:
                first_day = day
                break
        return first_day