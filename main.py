import argparse
import json
import os
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path
from time import perf_counter


def solution_data(problem, route, legs, score):
    from validation import chromosome

    return {
        "koha_dite": score,
        "renditja": route,
        "perjashtime_delta_v": sum(leg[3] > problem.dv_threshold for leg in legs),
        "transferimet": [
            {"nga": source, "te": target, "nisja_dite": departure,
             "fluturimi_dite": duration, "mberritja_dite": departure + duration,
             "delta_v_m_s": dv}
            for source, (target, departure, duration, dv) in zip(route, legs)
        ],
        "vektori_esa": chromosome(route, legs) if score is not None else None,
    }


def run(instance, attempts):
    results = Path(__file__).resolve().parent / "results"
    os.environ.setdefault("MPLCONFIGDIR", str(results / ".matplotlib"))

    from algorithm import initial_solution
    from data_loader import load_problem
    from optimization import two_opt
    from validation import validate
    from visualization import save_plot

    start = perf_counter()
    print(f"===== KEPLERIAN TOMATO TSP · {instance.upper()} =====")
    print("Duke lexuar të dhënat...")
    problem = load_problem(instance)
    print(f"Numri i objektivave: {problem.n_tomatoes}")
    print("Duke ekzekutuar Greedy...", flush=True)
    route, legs = initial_solution(problem)
    initial_score, reason = validate(problem, route, legs)
    initial = (route, legs, initial_score)
    final = initial
    improvement = None

    if initial_score is not None:
        print(f"Koha fillestare: {initial_score:.6f} ditë")
        print("Duke ekzekutuar optimizimin...", flush=True)
        route, legs = two_opt(problem, route, legs, attempts)
        final_score, reason = validate(problem, route, legs)
        final = (route, legs, final_score)
        if final_score is not None:
            improvement = 100 * (initial_score - final_score) / initial_score
            print(f"Koha pas optimizimit: {final_score:.6f} ditë")
            print(f"Përmirësimi: {improvement:.3f}%")

    visited = len(set(route))
    valid = reason is None
    print(f"Objektivat e vizituara: {visited}/{problem.n_tomatoes}")
    print(f"Validimi: {'VALID' if valid else 'INVALID'}")
    if not valid:
        if visited < problem.n_tomatoes:
            print("Greedy nuk gjeti transferim të lejuar drejt grupit vijues "
                  "brenda kërkimit dhe kufizimeve.")
        print(reason)

    results.mkdir(exist_ok=True)
    output = results / f"{instance}.json"
    if valid:
        save_plot(problem, initial, final, results / f"{instance}.png")

    elapsed = perf_counter() - start
    result = {
        "instanca": instance,
        "validimi": "VALID" if valid else "INVALID",
        "arsyeja": reason,
        "objektiva": problem.n_tomatoes,
        "objektiva_te_vizituara": visited,
        "permiresimi_perqind": improvement,
        "ekzekutimi_sekonda": elapsed,
        "greedy": solution_data(problem, *initial),
        "pas_2_opt": solution_data(problem, *final) if initial_score is not None else None,
    }
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
                      encoding="utf-8")
    print(f"Koha e ekzekutimit: {elapsed:.2f} sekonda")
    print(f"Rezultatet u ruajtën në {output.relative_to(output.parent.parent)}.")
    return valid


def main():
    parser = argparse.ArgumentParser(description="Zgjidh instancat zyrtare të ESA SpOC 4.")
    parser.add_argument("instance", nargs="?", default="small",
                        choices=["small", "medium", "large", "all"])
    parser.add_argument("--iteracione", type=int, default=32,
                        help="Numri i provave 2-opt për çdo instancë.")
    args = parser.parse_args()
    if args.iteracione < 0:
        parser.error("--iteracione duhet të jetë zero ose më i madh.")

    entry = Path(__file__).resolve()
    local_env = entry.parent / ".venv"
    local_python = local_env / ("python.exe" if os.name == "nt" else "bin/python")
    if (find_spec("pykep") is None and local_python.is_file()
            and local_env.resolve() != Path(sys.prefix).resolve()):
        env = os.environ.copy()
        if os.name == "nt":
            env["PATH"] = os.pathsep.join(
                (str(local_env), str(local_env / "Library" / "bin"), env.get("PATH", ""))
            )
        return subprocess.call([str(local_python), "-u", str(entry), *sys.argv[1:]], env=env)

    instances = ["small", "medium", "large"] if args.instance == "all" else [args.instance]
    valid = True
    for instance in instances:
        try:
            if not run(instance, args.iteracione):
                valid = False
        except ImportError as error:
            print(f"Gabim varësish: {error}. Krijo mjedisin me conda env create -f environment.yml.")
            return 1
        except (OSError, ValueError, RuntimeError) as error:
            print(f"Gabim për {instance}: {error}")
            valid = False
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
