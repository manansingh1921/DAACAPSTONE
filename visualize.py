"""
Mini-Courier Planner - route map plot
Student : Manan | Roll No : 2501410079 | B.Tech CSE (Cyber Security)
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_route(graph, plan, path, title="Delivery route"):
    fig, ax = plt.subplots(figsize=(8, 6.5))
    drawn = set()
    for u, nbrs in graph.adj.items():
        for v, _ in nbrs:
            if (v, u) in drawn:
                continue
            drawn.add((u, v))
            ax.plot([graph.pos[u][0], graph.pos[v][0]], [graph.pos[u][1], graph.pos[v][1]],
                    color="#cfd4da", lw=0.8, zorder=1)
    xs = [graph.pos[n][0] for n in graph.adj]
    ys = [graph.pos[n][1] for n in graph.adj]
    ax.scatter(xs, ys, s=28, color="#9aa3ad", zorder=2)

    full = plan.full_path
    for a, b in zip(full, full[1:]):
        ax.plot([graph.pos[a][0], graph.pos[b][0]], [graph.pos[a][1], graph.pos[b][1]],
                color="#d1495b", lw=2.2, zorder=3)

    stops = plan.route[1:-1]
    ax.scatter([graph.pos[s][0] for s in stops], [graph.pos[s][1] for s in stops],
               s=120, color="#2e86ab", zorder=4, edgecolor="white")
    for order, s in enumerate(stops, start=1):
        ax.annotate(str(order), graph.pos[s], color="white", ha="center", va="center",
                    fontsize=8, fontweight="bold", zorder=5)
        ax.annotate(graph.name(s), graph.pos[s], xytext=(6, 8), textcoords="offset points",
                    fontsize=7, zorder=5)
    depot = plan.route[0]
    ax.scatter(*graph.pos[depot], s=260, marker="*", color="#f2a900", edgecolor="black", zorder=6)
    ax.annotate("Depot", graph.pos[depot], xytext=(8, -14), textcoords="offset points",
                fontsize=8, fontweight="bold", zorder=6)

    ax.set_title(f"{title}\nstops numbered in visiting order | total {plan.route_length:.1f} km")
    ax.set_aspect("equal", adjustable="datalim")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
