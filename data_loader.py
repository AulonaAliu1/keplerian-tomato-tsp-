from pathlib import Path

from pykep import DAY2SEC

from esa.kttsp import KTTSP


DATASETS = {"small": "easy.kttsp", "medium": "medium.kttsp", "large": "hard.kttsp"}


def load_problem(instance):
    path = Path(__file__).resolve().parent / "data" / DATASETS[instance]
    if not path.is_file():
        raise FileNotFoundError(f"Mungon dataset-i zyrtar {path}")
    problem = KTTSP(path)
    problem.periods = [target.compute_period(problem.t0) / DAY2SEC
                       for target in problem.tomatoes]
    return problem
