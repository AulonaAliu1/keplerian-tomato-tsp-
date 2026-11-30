from functools import lru_cache
from math import isfinite
from random import Random

from transfer import lambert_transfer


@lru_cache(maxsize=64)
def time_grid(wait_periods, flight_periods, samples):
    pairs = []
    for wait in range(wait_periods * samples + 1):
        for flight in range(1, flight_periods * samples + 1):
            pairs.append((wait + flight, wait, flight))
    return sorted(pairs)


def earliest_transfer(problem, source, targets, time, exceptions, end_time, extended=True):
    if not targets:
        return None

    orbits = problem.tomato_orbital_parameters
    radius = orbits[source, 0]
    inclination = orbits[source, 2]
    targets = sorted(targets, key=lambda target: (
        abs(orbits[target, 0] - radius) / radius
        + abs(orbits[target, 2] - inclination), target
    ))
    periods = problem.periods
    step_period = periods[source]
    cross_orbit = abs(orbits[targets[0], 0] / radius - 1) > 0.5
    if cross_orbit:
        step_period = max(step_period, periods[targets[0]])

    # Provojme fillimisht nje rrjete te shkurter dhe e zgjerojme kur duhet.
    grids = [(1, 1, 8, 12), (2, 2, 12, 24), (3, 3, 20, len(targets))]
    if extended:
        grids.append((3, 8, 24, len(targets)))
    if cross_orbit:
        grids = [(1, 1, 12, 8), (2, 2, 24, 16), (3, 2, 36, len(targets))]

    best_exception = None
    for wait_periods, flight_periods, samples, limit in grids:
        step = step_period / samples
        candidates = targets[:limit]
        for _, wait_index, flight_index in time_grid(wait_periods, flight_periods, samples):
            departure = time + wait_index * step
            duration = problem.min_tof + (flight_index - 1) * step
            if departure + duration > end_time:
                break
            for target in candidates:
                dv, _, _, _ = lambert_transfer(problem, source, target, departure, duration)
                if not isfinite(dv):
                    continue
                leg = (target, departure, duration, float(dv))
                if dv <= problem.dv_threshold:
                    return leg
                if exceptions and dv <= problem.dv_threshold_exception:
                    if cross_orbit:
                        return leg
                    if best_exception is None or departure + duration < sum(best_exception[1:3]):
                        best_exception = leg
    # Ruajme perjashtimet per kalimet ku kufiri normal nuk arrihet.
    return best_exception


def start_groups(problem, width):
    orbits = problem.tomato_orbital_parameters
    by_radius = sorted(range(problem.n_tomatoes), key=lambda target: orbits[target, 0])
    split = max(range(1, len(by_radius)), key=lambda i: (
        orbits[by_radius[i], 0] / orbits[by_radius[i - 1], 0]
    ))
    if orbits[by_radius[split], 0] < 1.5 * orbits[by_radius[split - 1], 0]:
        return [by_radius]

    def by_inclination(target):
        return orbits[target, 2]

    inner = sorted(by_radius[:split], key=by_inclination)
    outer = sorted(by_radius[split:], key=by_inclination)

    # Grupojme orbitat e aferta dhe pershkojme orbitat e jashtme sipas pjerresise.
    inner_groups = [[inner[0]]]
    for target in inner[1:]:
        if by_inclination(target) - by_inclination(inner_groups[-1][-1]) > 0.35:
            inner_groups.append([])
        inner_groups[-1].append(target)

    groups = [inner_groups[0]]
    outer_group = []
    middle_groups = iter(inner_groups[1:-1])
    next_inner = next(middle_groups, None)
    for target in outer:
        inclination = by_inclination(target)
        if next_inner and inclination >= by_inclination(next_inner[len(next_inner) // 2]):
            if outer_group:
                groups.append(outer_group)
            groups.append(next_inner)
            next_inner = next(middle_groups, None)
            outer_group = []
        if outer_group and inclination - by_inclination(outer_group[0]) > width:
            groups.append(outer_group)
            outer_group = []
        outer_group.append(target)
    groups.append(outer_group)
    if len(inner_groups) > 1:
        groups.append(inner_groups[-1])
    return groups


def greedy(problem, groups, start):
    route = [start]
    legs = []
    time = problem.t0.mjd2000
    exceptions = problem.n_dv_exception
    for group in groups:
        pending = set(group) - {start}
        while pending:
            leg = earliest_transfer(problem, route[-1], pending, time, exceptions, problem.max_time)
            if leg is None:
                return route, legs
            target, departure, duration, dv = leg
            route.append(target)
            legs.append(leg)
            pending.remove(target)
            time = departure + duration
            exceptions -= int(dv > problem.dv_threshold)
    return route, legs


def initial_solution(problem):
    rng = Random(4)
    best_route, best_legs = [], []
    for width, reverse in [(0.08, False), (0.08, True), (0.045, False), (0.045, True)]:
        groups = start_groups(problem, width)
        if reverse:
            groups.reverse()
        start = groups[0][0] if width == 0.08 else rng.choice(groups[0])
        route, legs = greedy(problem, groups, start)
        if len(route) == problem.n_tomatoes:
            return route, legs
        if len(route) > len(best_route):
            best_route, best_legs = route, legs
    return best_route, best_legs
