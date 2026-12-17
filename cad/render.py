"""Renders para o agente e para revisão humana: robô montado em 4 vistas e
as mesas da A1 mini. Lê os STLs de cad/out (gerados por build.py)."""
import sys
from pathlib import Path

import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parent))
import params as P

HERE = Path(__file__).resolve().parent
OUT, RENDERS = HERE / "out", HERE / "renders"
THIRD = P.ROOT / "third_party" / "mdd32-bot"
COLORS = {"base": "#0f8a6e", "deck": "#7fb9aa", "skid": "#4a5552", "motor": "#8a9592", "shaft": "#555555",
          "wheel": "#2b2f2e", "battery": "#3a62c4", "tof": "#8b3fd1", "switch": "#c27a12", "standoffs": "#b3bcb9"}
VIEWS = [("Isométrica", 22, -58), ("Topo (frente para cima)", 90, -90), ("Frente", 0, -90), ("Lateral direita", 0, 0)]


def color(name):
    return next((v for k, v in COLORS.items() if name.startswith(k)), "#999999")


def assembly_views():
    meshes = {f.stem: trimesh.load(f) for f in sorted((OUT / "asm").glob("*.stl"))}
    fig = plt.figure(figsize=(14, 11))
    for i, (title, el, az) in enumerate(VIEWS):
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        for name, m in meshes.items():
            alpha = 0.35 if name == "deck" else 0.95
            ax.add_collection3d(Poly3DCollection(m.vertices[m.faces], facecolor=color(name), edgecolor="none", alpha=alpha))
        ax.set_xlim(-65, 65), ax.set_ylim(-65, 65), ax.set_zlim(-5, 65)
        ax.set_box_aspect((130, 130, 70)), ax.view_init(el, az), ax.set_axis_off()
        ax.set_title(title, fontsize=12)
    fig.suptitle(f"Robô montado · Ø{P.ROBOT_D:.0f} × {P.TOP_Z:.0f} mm · bitola {P.TRACK:.1f} mm", fontsize=14, fontweight="bold")
    plt.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(RENDERS / "montagem_4vistas.png", dpi=110)
    plt.close(fig)


def footprint(path):
    m = trimesh.load(path)
    e = m.extents
    if e[0] < e[1] and e[0] < e[2]:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    elif e[1] < e[0] and e[1] < e[2]:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    pts = m.vertices[:, :2]
    pts = pts - (pts.min(0) + pts.max(0)) / 2
    return pts[ConvexHull(pts).vertices]


def plates():
    fp = {"base": footprint(OUT / "print_base.stl"), "deck": footprint(OUT / "print_deck.stl"),
          "skid": footprint(OUT / "print_skid.stl"), "wheel": footprint(THIRD / "MDD32_Bot-Wheel.stl"),
          "tire": footprint(THIRD / "MDD32_Bot-Tire.stl")}
    layout = [("Mesa 1 · PLA/PETG", [("base", 90, 90)]),
              ("Mesa 2 · PLA/PETG", [("deck", 62, 90), ("skid", 138, 163), ("skid", 160, 163), ("wheel", 150, 21), ("wheel", 150, 55)]),
              ("Mesa 3 · TPU 95A", [("tire", 60, 90), ("tire", 120, 90)])]
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.4))
    for ax, (title, items) in zip(axs, layout):
        ax.add_patch(Rectangle((0, 0), P.BED_X, P.BED_Y, fc="#eef1f0", ec="#5d6b67"))
        for g in range(10, int(P.BED_X), 10):
            ax.plot([g, g], [0, P.BED_Y], color="#d5dcd9", lw=0.5)
            ax.plot([0, P.BED_X], [g, g], color="#d5dcd9", lw=0.5)
        for k, x, y in items:
            ax.add_patch(MPoly(fp[k] + [x, y], closed=True, fc=color("wheel" if k == "tire" else k), ec="#1b2422", lw=0.6, alpha=0.85))
        ax.set_xlim(-5, P.BED_X + 5), ax.set_ylim(-5, P.BED_Y + 5), ax.set_aspect("equal"), ax.axis("off")
        ax.set_title(title)
    fig.suptitle(f"Bambu Lab A1 mini · mesa {P.BED_X:.0f} × {P.BED_Y:.0f} mm, grade de 10 mm", fontsize=14, fontweight="bold")
    plt.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(RENDERS / "mesas_a1mini.png", dpi=110)
    plt.close(fig)


def main():
    RENDERS.mkdir(exist_ok=True)
    assembly_views()
    plates()
    print(f"renders em {RENDERS.relative_to(P.ROOT)}/")


if __name__ == "__main__":
    main()
