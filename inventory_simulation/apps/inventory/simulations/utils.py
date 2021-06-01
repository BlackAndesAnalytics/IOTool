def round_superior(param1, param2):
    return param1 if (param1 % param2 == 0) else param1 + (param2 - (param1 % param2))
