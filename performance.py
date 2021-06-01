import asyncio

from profilehooks import profile
import numpy as np
import pandas as pd

max = 2000
data = {
    "a": 3,
    "b": 34656,
    "c": 3,
    "d": 34656,
    "e": 3,
    "f": 34656,
    "g": 3,
    "h": 34656,
    "i": 3,
    "j": 34656,
}


@profile
def test_list():
    l = list()
    for n in range(0, max):
        l.append(data)
    # print(l)


@profile
def test_array():
    a = []
    for n in range(0, max):
        a.append(data)
        np.array(list(map(lambda k: k["a"], a))).mean()


@profile
def num_array():
    n = np.array([data])
    for n in range(0, max):
        n = np.append(n, [data])
    # print(n)


# num_array()


@profile
def df_array():
    d = pd.DataFrame()
    for n in range(0, max):
        d = d.append(data, ignore_index=True)
    # print(d)


# test_list()
# test_array()
# num_array()
# df_array()

a = []


async def add(value):
    print(f"add method called {value}")
    a.append(value)


async def process():
    for i in range(0, 1000):
        await add(i)
    print(a)


asyncio.run(process())
