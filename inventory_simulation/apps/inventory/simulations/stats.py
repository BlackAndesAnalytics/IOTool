import math
import decimal
import ipdb


def linear_least_squares_regression(x, y):
    sumxy = 0
    sumx = 0
    sumy = 0
    sumx2 = 0
    n = 0

    for i in range(0, y.__len__()):
        if y[i] != float("inf"):
            n = n + 1
            sumx = sumx + float(x[i])
            sumy = sumy + float(y[i])
            sumxy = sumxy + float(x[i]) * float(y[i])
            sumx2 = sumx2 + float(x[i] ** 2)

    if (n * sumx2 - (sumx ** 2)) == 0:
        return [0, 0]
    # ipdb.set_trace()
    a = (n * sumxy - sumx * sumy) / (n * sumx2 - (sumx ** 2))
    b = (sumx2 * sumy - sumx * sumxy) / (n * sumx2 - (sumx ** 2))

    return [a, b]


POWER_FIT_INDEX = 0
POWER_AE_INDEX = 1
EXPO_FIT_INDEX = 2
EXPO_AE_INDEX = 3


def generate_fit_list(
    inventory: list,
    lost_margin: list,
    log_inventory: list,
    log_lost_margin: list,
    nsim: int) -> list:

    [m, n] = linear_least_squares_regression(log_inventory, log_lost_margin)
    power_fit = []
    for i in range(0, nsim):
        a = math.exp(n)
        b = round(inventory[i]) ** m
        power_fit.append(a * b)

    power_AE = []
    for i in range(0, nsim):
        power_AE.append(abs(lost_margin[i] - power_fit[i]))

    [m2, n2] = linear_least_squares_regression(inventory, log_lost_margin)
    expo_fit = []
    for i in range(0, nsim):
        a = math.exp(n2)
        b = math.exp(round(inventory[i]) * m2)
        expo_fit.append(a * b)

    expo_AE = []
    for i in range(0, nsim):
        expo_AE.append(abs(lost_margin[i] - expo_fit[i]))

    cumulative_error_P = sum(power_AE)
    cumulative_error_E = sum(expo_AE)
    fit = power_fit if cumulative_error_P <= cumulative_error_E else expo_fit

    return fit
