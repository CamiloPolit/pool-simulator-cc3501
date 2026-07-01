import numpy as np

from utils import colliders

import table


class Ball:
    def __init__(self, name, position, color, is_cue=False):
        self.name = name
        self.position = np.array(position, dtype=np.float64)
        self.start_position = np.array(position, dtype=np.float64)
        self.velocity = np.zeros(3, dtype=np.float64)
        self.radius = table.BALL_RADIUS
        self.color = color
        self.is_cue = is_cue

        self.active = True    # sigue en la mesa (no embolsada del todo)
        self.falling = False  # animando caida por gravedad dentro del agujero
        self.vertical_velocity = 0.0

        self.collider = colliders.Sphere(name, self.radius)
        self.collider.set_position(self.position)

    def speed_xz(self):
        return float(np.hypot(self.velocity[0], self.velocity[2]))
