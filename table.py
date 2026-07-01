"""Geometria y colliders de la mesa de pool (version simplificada).

La mesa se modela en el plano XZ (Y es la vertical). Las bandas son cajas
delgadas alrededor del borde de la zona de juego, registradas como AABB en el
mismo CollisionManager que usan las bolas (utils/colliders.py), igual que el
patron jugador-vs-bloques de auxiliares/aux10/P5.py. Los agujeros son zonas
circulares de "captura" cerca de las esquinas/mitades de banda.
"""
import numpy as np

from utils import colliders

HALF_LENGTH = 1.20   # mitad del largo de la mesa (eje X)
HALF_WIDTH = 0.62    # mitad del ancho de la mesa (eje Z)
WALL_THICKNESS = 0.25
CUSHION_HEIGHT = 0.10
BED_THICKNESS = 0.05

BALL_RADIUS = 0.052
POCKET_RADIUS = 0.10

FELT_COLOR = [0.05, 0.35, 0.12]
WOOD_COLOR = [0.30, 0.16, 0.07]
POCKET_COLOR = [0.02, 0.02, 0.02]

# Cada cushion conoce su eje (0=X, 2=Z), el signo de su normal (hacia donde
# "empuja" a la bola) y el limite (coordenada de borde de la zona jugable).
CUSHIONS = [
    {
        "name": "cushion_east", "axis": 0, "sign": 1, "limit": HALF_LENGTH,
        "min": [HALF_LENGTH, -1.0, -HALF_WIDTH - WALL_THICKNESS],
        "max": [HALF_LENGTH + WALL_THICKNESS, 1.0, HALF_WIDTH + WALL_THICKNESS],
    },
    {
        "name": "cushion_west", "axis": 0, "sign": -1, "limit": -HALF_LENGTH,
        "min": [-HALF_LENGTH - WALL_THICKNESS, -1.0, -HALF_WIDTH - WALL_THICKNESS],
        "max": [-HALF_LENGTH, 1.0, HALF_WIDTH + WALL_THICKNESS],
    },
    {
        "name": "cushion_north", "axis": 2, "sign": 1, "limit": HALF_WIDTH,
        "min": [-HALF_LENGTH - WALL_THICKNESS, -1.0, HALF_WIDTH],
        "max": [HALF_LENGTH + WALL_THICKNESS, 1.0, HALF_WIDTH + WALL_THICKNESS],
    },
    {
        "name": "cushion_south", "axis": 2, "sign": -1, "limit": -HALF_WIDTH,
        "min": [-HALF_LENGTH - WALL_THICKNESS, -1.0, -HALF_WIDTH - WALL_THICKNESS],
        "max": [HALF_LENGTH + WALL_THICKNESS, 1.0, -HALF_WIDTH],
    },
]

POCKETS = [
    {"name": "pocket_NE", "center": np.array([HALF_LENGTH, 0.0, HALF_WIDTH])},
    {"name": "pocket_NW", "center": np.array([-HALF_LENGTH, 0.0, HALF_WIDTH])},
    {"name": "pocket_SE", "center": np.array([HALF_LENGTH, 0.0, -HALF_WIDTH])},
    {"name": "pocket_SW", "center": np.array([-HALF_LENGTH, 0.0, -HALF_WIDTH])},
    {"name": "pocket_N", "center": np.array([0.0, 0.0, HALF_WIDTH])},
    {"name": "pocket_S", "center": np.array([0.0, 0.0, -HALF_WIDTH])},
]


def build_cushion_colliders(manager):
    """Registra las bandas como AABB en el CollisionManager y retorna un dict
    name -> metadata (axis/sign/limit) para resolver la colision despues."""
    meta = {}
    for cushion in CUSHIONS:
        aabb = colliders.AABB(cushion["name"], cushion["min"], cushion["max"])
        manager.add_collider(aabb)
        meta[cushion["name"]] = cushion
    return meta
