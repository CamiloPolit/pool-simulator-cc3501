import numpy as np

MAX_POWER = 1.0
MAX_SHOT_SPEED = 5.5     # m/s, velocidad del disparo a potencia maxima
CHARGE_RATE = 1.1        # potencia ganada por segundo mientras se mantiene presionado


class Cue:
    """Apuntado (angulo, controlado con el mouse) y potencia (cargada
    manteniendo presionado el boton izquierdo, disparada al soltar)."""

    def __init__(self):
        self.aim_yaw = 0.0
        self.charging = False
        self.power = 0.0

    def direction(self):
        return np.array([np.cos(self.aim_yaw), 0.0, np.sin(self.aim_yaw)])

    def start_charge(self):
        self.charging = True
        self.power = 0.0

    def update_charge(self, dt):
        if self.charging:
            self.power = min(self.power + CHARGE_RATE * dt, MAX_POWER)

    def release(self):
        """Retorna (direccion, velocidad_escalar) del disparo y reinicia la carga."""
        direction = self.direction()
        speed = self.power * MAX_SHOT_SPEED
        self.charging = False
        self.power = 0.0
        return direction, speed
