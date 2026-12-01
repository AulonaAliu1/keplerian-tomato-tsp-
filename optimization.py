from random import Random

from algorithm import earliest_transfer
from validation import validate


def schedule_suffix(problem, order, prefix, previous):
    time = sum(prefix[-1][1:3]) if prefix else problem.t0.mjd2000
    exceptions = problem.n_dv_exception - sum(
        leg[3] > problem.dv_threshold for leg in prefix
    )
    latest = sum(previous[-1][1:3]) - 1e-9
    legs = prefix.copy()
    for index in range(len(prefix), len(order) - 1):
        old = previous[index]
        target = order[index + 1]
        remaining = len(order) - index - 2
        end = latest - remaining * problem.min_tof
        matching_leg = old[0] == target and (
            index == 0 or previous[index - 1][0] == order[index]
        )
        if matching_leg and old[1] >= time and sum(old[1:3]) <= end:
            end = sum(old[1:3])
            fallback = old if old[3] <= problem.dv_threshold or exceptions else None
        else:
            fallback = None
        leg = earliest_transfer(problem, order[index], [target], time, exceptions, end,
                                extended=False)
        if leg is None:
            leg = fallback
        if leg is None:
            return None
        time = sum(leg[1:3])
        exceptions -= int(leg[3] > problem.dv_threshold)
        legs.append(leg)
    return legs


def two_opt(problem, route, legs, attempts):
    rng = Random(23)
    size = len(route)
    orbits = problem.tomato_orbital_parameters
    for trial in range(attempts):
        if size < 3:
            break
        # Provojmë ta kthejmë rendin e disa domateve radhazi.
        # Domatja e parë mbetet pika e nisjes.
        first = rng.randrange(max(1, size - min(size, 80)), size - 1)
        if trial % 4 == 0:
            first = rng.randrange(1, size - 1)
        last = rng.randint(first + 1, min(size - 1, first + 4))
        a, b = orbits[route[first]], orbits[route[last]]
        if abs(a[0] / b[0] - 1) > 0.1 or abs(a[2] - b[2]) > 0.18:
            continue
        candidate = route[:first] + route[first:last + 1][::-1] + route[last + 1:]
        # Kur ndryshon rendi, duhet t'i llogarisim përsëri kohët e kalimeve pas tij.
        new_legs = schedule_suffix(problem, candidate, legs[:first - 1], legs)
        if new_legs is None or sum(new_legs[-1][1:3]) >= sum(legs[-1][1:3]):
            continue
        score, _ = validate(problem, candidate, new_legs)
        if score is not None:
            route, legs = candidate, new_legs
    return route, legs
