"""Simulacion fisica del pool: integracion, friccion de rodadura,
colisiones bola-bola, colisiones bola-banda (reusando utils/colliders.py) y
caida real bajo gravedad de una bola embolsada.
"""
import numpy as np

import table

GRAVITY = -9.8            # m/s^2, usada solo durante la caida en el agujero
ROLLING_FRICTION = 0.9    # m/s^2 de desaceleracion mientras la bola rueda
RESTITUTION_CUSHION = 0.85
MIN_SPEED = 0.012         # bajo este umbral consideramos la bola detenida
POT_FALL_Y = -0.5         # profundidad a la que termina la animacion de caida


def integrate(ball, dt):
    """Avanza la posicion de una bola un paso dt (metodo de Euler)."""
    if ball.falling:
        # Cinematica real bajo gravedad: v += g*dt ; y += v*dt
        ball.vertical_velocity += GRAVITY * dt
        ball.position[1] += ball.vertical_velocity * dt
        return

    speed = np.linalg.norm(ball.velocity)
    if speed > 0:
        decel = ROLLING_FRICTION * dt
        new_speed = max(speed - decel, 0.0)
        if new_speed <= MIN_SPEED:
            ball.velocity[:] = 0.0
        else:
            ball.velocity *= new_speed / speed

    ball.position += ball.velocity * dt
    ball.collider.set_position(ball.position)


def any_ball_moving(balls):
    return any(
        (b.speed_xz() > MIN_SPEED) or b.falling
        for b in balls if b.active
    )


def resolve_ball_ball(balls):
    """Colision elastica esfera-esfera (masas iguales): se intercambia solo
    la componente normal de la velocidad relativa, mas correccion posicional
    para deshacer el overlap."""
    n = len(balls)
    for i in range(n):
        b1 = balls[i]
        if not b1.active or b1.falling:
            continue
        for j in range(i + 1, n):
            b2 = balls[j]
            if not b2.active or b2.falling:
                continue

            if not b1.collider.detect_collision(b2.collider):
                continue

            delta = b2.position - b1.position
            delta[1] = 0.0
            dist = np.linalg.norm(delta)
            min_dist = b1.radius + b2.radius
            if dist < 1e-9:
                delta = np.array([1.0, 0.0, 0.0])
                dist = 1e-9
            normal = delta / dist

            overlap = min_dist - dist
            if overlap > 0:
                b1.position -= normal * (overlap / 2)
                b2.position += normal * (overlap / 2)

            rel_vel = b1.velocity - b2.velocity
            vel_along_normal = np.dot(rel_vel, normal)
            if vel_along_normal > 0:
                b1.velocity = b1.velocity - vel_along_normal * normal
                b2.velocity = b2.velocity + vel_along_normal * normal

            b1.collider.set_position(b1.position)
            b2.collider.set_position(b2.position)


def resolve_ball_cushions(ball, manager, cushions_meta):
    """Resuelve colision bola-banda usando el CollisionManager compartido
    (mismo patron que el jugador contra bloques AABB en aux10/P5.py)."""
    if ball.falling or not ball.active:
        return

    names = manager.check_collision(ball.name)
    for name in names:
        meta = cushions_meta.get(name)
        if meta is None:
            continue
        axis = meta["axis"]
        sign = meta["sign"]
        limit = meta["limit"]

        if sign > 0:
            ball.position[axis] = limit - ball.radius
        else:
            ball.position[axis] = limit + ball.radius

        ball.velocity[axis] = -ball.velocity[axis] * RESTITUTION_CUSHION

    ball.collider.set_position(ball.position)


def check_pockets(balls):
    """Si el centro de una bola entra al radio de un agujero, se activa la
    caida bajo gravedad (ver `integrate`)."""
    for ball in balls:
        if not ball.active or ball.falling:
            continue
        for pocket in table.POCKETS:
            dx = ball.position[0] - pocket["center"][0]
            dz = ball.position[2] - pocket["center"][2]
            if np.hypot(dx, dz) < table.POCKET_RADIUS:
                ball.falling = True
                ball.vertical_velocity = 0.0
                ball.velocity[:] = 0.0
                break
