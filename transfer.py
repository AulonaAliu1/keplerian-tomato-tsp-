from math import dist, inf

import pykep as pk

from esa.kttsp import MU_MOON


def lambert_transfer(problem, source, target, departure, duration):
    r1, v1 = problem.tomatoes[source].eph(departure)
    r2, v2 = problem.tomatoes[target].eph(departure + duration)
    seconds = duration * pk.DAY2SEC
    best_cost, best_velocity = inf, None
    # Si te ESA, provojme te dy drejtimet dhe te gjitha zgjidhjet e Lambert-it.
    for clockwise in (False, True):
        try:
            solution = pk.lambert_problem(r1, r2, seconds, MU_MOON, clockwise, problem.max_revs)
        except (RuntimeError, ValueError):
            continue
        for start_velocity, end_velocity in zip(solution.get_v1(), solution.get_v2()):
            cost = dist(v1, start_velocity) + dist(v2, end_velocity)
            if cost < best_cost:
                best_cost, best_velocity = cost, start_velocity
    return best_cost, best_velocity, r1, r2
