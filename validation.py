from math import isfinite


def chromosome(route, legs):
    return [leg[1] for leg in legs] + [leg[2] for leg in legs] + list(route)


def validate(problem, route, legs):
    size = problem.n_tomatoes
    if set(route) != set(range(size)) or len(route) != size:
        return None, f"Janë vizituar {len(set(route))}/{size} objektiva unikë."
    if len(legs) != size - 1:
        return None, f"Priten {size - 1} transferime."

    previous_arrival = problem.t0.mjd2000
    for index, (target, departure, duration, _) in enumerate(legs, start=1):
        if target != route[index]:
            return None, f"Transferimi {index} ka objektivin e gabuar."
        if not (isfinite(departure) and isfinite(duration)):
            return None, f"Transferimi {index} ka kohë jo të fundme."
        if departure < previous_arrival or duration < problem.min_tof:
            return None, f"Transferimi {index} shkel kufizimet kohore."
        previous_arrival = departure + duration
    if previous_arrival > problem.max_time:
        return None, "Mbërritja e fundit tejkalon afatin."

    score, permutation, delta_v, timing, exceptions = problem.fitness(chromosome(route, legs))
    if permutation != 0:
        return None, "ESA: renditja nuk është një permutim."
    if delta_v != 0:
        return None, f"ESA: {-delta_v} transferime tejkalojnë kufirin maksimal të delta-v."
    if timing != 0:
        return None, f"ESA: {-timing} transferime mbivendosen në kohë."
    if exceptions > 0:
        return None, f"ESA: janë përdorur {exceptions} përjashtime mbi numrin e lejuar."
    return float(score), None
