import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pykep as pk

from esa.kttsp import MU_MOON
from transfer import lambert_transfer


def transfer_points(problem, source, target, departure, duration):
    seconds = duration * pk.DAY2SEC
    _, best_velocity, r1, r2 = lambert_transfer(problem, source, target, departure, duration)
    if best_velocity is None:
        raise ValueError(f"Trajektorja Lambert nuk u gjet për {source} → {target}.")

    points = [r1]
    # Mostrojme harkun perkates te Lambert-it duke perdorur shpejtesine e zgjedhur.
    for elapsed in np.linspace(0, seconds, 49)[1:-1]:
        position, _ = pk.propagate_lagrangian(r1, best_velocity, float(elapsed), MU_MOON)
        points.append(position)
    return np.array(points + [r2]).T / 1000


def draw_route(ax, problem, route, legs, title, score):
    time = problem.t0.mjd2000
    positions = [problem.tomatoes[route[0]].eph(time)[0]]
    for source, (target, departure, duration, _) in zip(route, legs):
        if departure > time:
            wait_positions = [
                problem.tomatoes[source].eph(float(t))[0]
                for t in np.linspace(time, departure, 32)
            ]
            ax.plot(*(np.array(wait_positions).T / 1000), color="darkorange",
                    linestyle=":", linewidth=0.65, alpha=0.65)
        ax.plot(*transfer_points(problem, source, target, departure, duration),
                color="steelblue", linewidth=0.65, alpha=0.55)
        time = departure + duration
        positions.append(problem.tomatoes[target].eph(time)[0])

    positions = np.array(positions) / 1000
    visits = ax.scatter(*positions.T, c=range(1, len(route) + 1), cmap="viridis",
                        s=14 if len(route) < 200 else 5, depthshade=False)
    ax.scatter(0, 0, 0, color="gray", s=24)
    ax.scatter(*positions[0], marker="^", s=40, color="white", edgecolor="black")
    ax.scatter(*positions[-1], marker="s", s=36, color="white", edgecolor="black")
    ax.text2D(0.04, 0.03, f"▲ Fillimi: ID {route[0]}    ■ Fundi: ID {route[-1]}",
              transform=ax.transAxes, fontsize=9)
    ax.set(title=f"{title} · {score:.3f} ditë", xlabel="X [km]", ylabel="Y [km]", zlabel="Z [km]")
    ax.set_box_aspect((1, 1, 1))
    limit = float(np.max(np.abs(positions))) * 1.15
    ax.set(xlim=(-limit, limit), ylim=(-limit, limit), zlim=(-limit, limit))
    return visits


def save_plot(problem, initial, final, path):
    figure, axes = plt.subplots(1, 2, figsize=(13, 6), subplot_kw={"projection": "3d"},
                                layout="constrained")
    try:
        draw_route(axes[0], problem, *initial[:2], "Greedy", initial[2])
        visits = draw_route(axes[1], problem, *final[:2], "Pas 2-opt", final[2])
        figure.colorbar(visits, ax=axes, shrink=0.65, label="Renditja e vizitave")
        figure.suptitle("Trajektorja hënore · transferimet me blu, pritjet me portokalli")
        figure.savefig(path, dpi=150)
    finally:
        plt.close(figure)
