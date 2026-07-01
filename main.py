"""Juego de Pool (version simplificada) - CC3501.

Controles:
  - Mouse: el taco apunta directo hacia donde esta el cursor, proyectado
    sobre el plano de la mesa (igual que un juego de pool real: el taco
    sigue al cursor, no su movimiento relativo).
  - Boton izquierdo (mantener presionado y soltar): carga potencia y dispara.
  - Boton derecho (arrastrar): orbita la camara alrededor de la mesa.
  - Rueda del mouse: zoom.
  - R: reinicia la partida (nuevo rack).

Solo se puede apuntar/disparar cuando todas las bolas estan detenidas.
"""
import os
import sys

sys.path.append(os.path.dirname(__file__))

import numpy as np
import pyglet
from pyglet import clock
from pyglet.gl import (
    GL_DEPTH_TEST, GL_TRIANGLES, GL_TRIANGLE_FAN,
    glClearColor, glEnable, glDisable,
)
from pyglet.graphics.shader import Shader, ShaderProgram
from pyglet.window import Window, mouse

import table
import physics
import grafica.transformations as tr
from ball import Ball
from cue import Cue
from utils import colliders, shapes
from utils.camera import OrbitCamera
from utils.drawables import DirectionalLight, Material, Model, PointLight
from utils.scene_graph import SceneGraph

ROOT = os.path.dirname(__file__)

BALL_COLORS = [
    [1.0, 1.0, 1.0],   # 0  bola blanca (cue)
    [0.95, 0.85, 0.05],  # 1
    [0.05, 0.10, 0.75],  # 2
    [0.80, 0.05, 0.05],  # 3
    [0.45, 0.05, 0.55],  # 4
    [0.95, 0.45, 0.05],  # 5
    [0.05, 0.45, 0.15],  # 6
    [0.55, 0.10, 0.10],  # 7
    [0.05, 0.05, 0.05],  # 8
    [0.95, 0.85, 0.30],  # 9
    [0.20, 0.30, 0.90],  # 10
    [0.90, 0.20, 0.20],  # 11
    [0.65, 0.20, 0.70],  # 12
    [0.95, 0.60, 0.20],  # 13
    [0.20, 0.65, 0.30],  # 14
    [0.65, 0.20, 0.20],  # 15
]


def init_pipeline(vert_path, frag_path):
    with open(vert_path) as f:
        vs = f.read()
    with open(frag_path) as f:
        fs = f.read()
    return ShaderProgram(Shader(vs, "vertex"), Shader(fs, "fragment"))


def screen_to_table_point(camera, screen_x, screen_y, plane_y):
    """Proyecta el punto de pantalla (screen_x, screen_y) como un rayo desde
    la camara y retorna donde ese rayo cruza el plano horizontal y=plane_y
    (la mesa). Esto permite que el taco apunte directo a donde esta el
    cursor, en vez de acumular movimiento relativo del mouse (lo segundo se
    "traba" en circulos porque el dx horizontal cambia de signo al dar la
    vuelta)."""
    view = tr.lookAt(camera.position, camera.focus, np.array([0, 1, 0], dtype=np.float32))
    proj = tr.perspective(90, camera.width / camera.height, 0.01, 100)
    inv_vp = np.linalg.inv(proj @ view)

    ndc_x = (screen_x / camera.width) * 2 - 1
    ndc_y = (screen_y / camera.height) * 2 - 1

    def unproject(ndc_z):
        clip = np.array([ndc_x, ndc_y, ndc_z, 1.0], dtype=np.float64)
        world = inv_vp @ clip
        return world[:3] / world[3]

    p_near = unproject(-1.0)
    p_far = unproject(1.0)
    direction = p_far - p_near
    norm = np.linalg.norm(direction)
    if norm < 1e-9:
        return None
    direction /= norm

    if abs(direction[1]) < 1e-6:
        return None

    t = (plane_y - p_near[1]) / direction[1]
    if t < 0:
        return None
    return p_near + direction * t


def rack_positions():
    """Formacion triangular estandar de 15 bolas (apex apuntando hacia la
    bola blanca, que parte en x negativo)."""
    spacing = table.BALL_RADIUS * 2.02
    apex_x = table.HALF_LENGTH * 0.45
    row_dx = spacing * np.sqrt(3) / 2

    positions = []
    for row in range(5):
        n = row + 1
        x = apex_x + row * row_dx
        z0 = -row * spacing / 2
        for k in range(n):
            z = z0 + k * spacing
            positions.append(np.array([x, table.BALL_RADIUS, z]))
    return positions


class Game:
    def __init__(self, world, pipeline):
        self.world = world
        self.pipeline = pipeline
        self.manager = colliders.CollisionManager()
        self.cushions_meta = table.build_cushion_colliders(self.manager)
        self.cue = Cue()
        self.score = 0
        self.balls = []
        self.sphere_shape = shapes.make_sphere()
        self.setup_balls()

    def setup_balls(self):
        # limpiar bolas previas de la escena/manager
        for ball in self.balls:
            if ball.name in self.world:
                self.world.remove_node(ball.name)
            self.manager.colliders = [c for c in self.manager.colliders if c.name != ball.name]

        self.balls = []
        cue_ball = Ball("ball_0", [-table.HALF_LENGTH * 0.55, table.BALL_RADIUS, 0.0],
                         BALL_COLORS[0], is_cue=True)
        self.balls.append(cue_ball)

        for i, pos in enumerate(rack_positions()):
            self.balls.append(Ball(f"ball_{i + 1}", pos, BALL_COLORS[i + 1]))

        for ball in self.balls:
            self.manager.add_collider(ball.collider)
            mesh = Model(self.sphere_shape["position"], self.sphere_shape["uv"],
                         self.sphere_shape["normal"], self.sphere_shape["indices"])
            self.world.add_node(
                ball.name,
                mesh=mesh,
                pipeline=self.pipeline,
                material=Material(diffuse=ball.color, ambient=[c * 0.35 for c in ball.color],
                                   specular=[0.6, 0.6, 0.6], shininess=80.0),
                position=ball.position.tolist(),
                scale=[ball.radius * 2, ball.radius * 2, ball.radius * 2],
            )

        self.cue.aim_yaw = 0.0
        self.score = 0

    def table_at_rest(self):
        return not physics.any_ball_moving(self.balls)

    def update(self, dt):
        self.cue.update_charge(dt)

        for ball in self.balls:
            if not ball.active:
                continue
            physics.integrate(ball, dt)

        physics.resolve_ball_ball(self.balls)

        for ball in self.balls:
            physics.resolve_ball_cushions(ball, self.manager, self.cushions_meta)

        physics.check_pockets(self.balls)

        for ball in self.balls:
            if ball.falling and ball.position[1] < physics.POT_FALL_Y:
                if ball.is_cue:
                    ball.position[:] = ball.start_position
                    ball.velocity[:] = 0.0
                    ball.vertical_velocity = 0.0
                    ball.falling = False
                    ball.collider.set_position(ball.position)
                else:
                    ball.active = False
                    ball.falling = False
                    self.score += 1

        # sincronizar posiciones con el scene graph
        for ball in self.balls:
            if ball.name in self.world:
                self.world[ball.name]["position"] = np.array(ball.position, dtype=np.float32)
                if not ball.active:
                    self.world.remove_node(ball.name)

    def shoot(self):
        direction, speed = self.cue.release()
        if speed <= 0.0:
            return
        cue_ball = self.balls[0]
        if not cue_ball.active or cue_ball.falling:
            return
        cue_ball.velocity = direction * speed


def build_static_scene(world, pipeline):
    cube_shape = shapes.Cube
    disc_shape = shapes.make_disc()

    bed_mesh = Model(cube_shape["position"], cube_shape["uv"], cube_shape["normal"], cube_shape["indices"])
    world.add_node(
        "table_bed",
        mesh=bed_mesh,
        pipeline=pipeline,
        material=Material(diffuse=table.FELT_COLOR, ambient=[c * 0.4 for c in table.FELT_COLOR],
                           specular=[0.05, 0.05, 0.05], shininess=8.0),
        position=[0, -table.BED_THICKNESS / 2, 0],
        scale=[2 * table.HALF_LENGTH, table.BED_THICKNESS, 2 * table.HALF_WIDTH],
    )

    for cushion in table.CUSHIONS:
        cmin = np.array(cushion["min"])
        cmax = np.array(cushion["max"])
        center = (cmin + cmax) / 2
        size = cmax - cmin
        center[1] = table.CUSHION_HEIGHT / 2
        size[1] = table.CUSHION_HEIGHT
        mesh = Model(cube_shape["position"], cube_shape["uv"], cube_shape["normal"], cube_shape["indices"])
        world.add_node(
            cushion["name"] + "_mesh",
            mesh=mesh,
            pipeline=pipeline,
            material=Material(diffuse=table.WOOD_COLOR, ambient=[c * 0.4 for c in table.WOOD_COLOR],
                               specular=[0.2, 0.2, 0.2], shininess=16.0),
            position=center.tolist(),
            scale=size.tolist(),
        )

    for pocket in table.POCKETS:
        mesh = Model(disc_shape["position"], disc_shape["uv"], disc_shape["normal"], disc_shape["indices"])
        pos = pocket["center"].copy()
        pos[1] = 0.002
        world.add_node(
            pocket["name"] + "_mesh",
            mesh=mesh,
            pipeline=pipeline,
            material=Material(diffuse=table.POCKET_COLOR, ambient=[0.01, 0.01, 0.01],
                               specular=[0.0, 0.0, 0.0], shininess=4.0),
            position=pos.tolist(),
            scale=[table.POCKET_RADIUS * 2, 1.0, table.POCKET_RADIUS * 2],
        )

    world.add_node(
        "sun",
        light=DirectionalLight(ambient=[0.3, 0.3, 0.3], diffuse=[0.5, 0.5, 0.5]),
        pipeline=pipeline,
        rotation=[-np.pi / 3, -np.pi / 4, 0],
    )

    # Lampara colgante sobre el centro de la mesa (luz posicional / PointLight).
    world.add_node(
        "table_lamp",
        light=PointLight(
            diffuse=[1.0, 0.92, 0.75],
            specular=[1.0, 1.0, 1.0],
            ambient=[0.08, 0.08, 0.08],
            constant=1.0,
            linear=0.06,
            quadratic=0.02,
        ),
        pipeline=pipeline,
        position=[0.0, 1.4, 0.0],
    )


def build_cue_stick(world, pipeline):
    cube_shape = shapes.Cube
    mesh = Model(cube_shape["position"], cube_shape["uv"], cube_shape["normal"], cube_shape["indices"])
    world.add_node(
        "cue_stick",
        mesh=mesh,
        pipeline=pipeline,
        material=Material(diffuse=[0.6, 0.45, 0.25], ambient=[0.25, 0.18, 0.1],
                           specular=[0.3, 0.3, 0.3], shininess=32.0),
        scale=[0.9, 0.025, 0.025],
    )


def update_cue_stick(world, game):
    cue_ball = game.balls[0]
    visible = cue_ball.active and not cue_ball.falling and game.table_at_rest()

    node = world["cue_stick"]
    if not visible:
        node["scale"] = np.array([0, 0, 0], dtype=np.float32)
        return

    direction = game.cue.direction()
    pullback = 0.16 + game.cue.power * 0.35
    stick_length = 0.9
    offset = cue_ball.radius + pullback + stick_length / 2
    pos = cue_ball.position - direction * offset
    node["position"] = np.array(pos, dtype=np.float32)
    node["rotation"] = np.array([0, -game.cue.aim_yaw, 0], dtype=np.float32)
    node["scale"] = np.array([stick_length, 0.022, 0.022], dtype=np.float32)


if __name__ == "__main__":
    window = Window(960, 600, "Pool - CC3501 (version simplificada)")
    window.set_mouse_visible(True)
    mouse_pos = [window.width / 2, window.height / 2]
    orbiting = [False]

    info_label = pyglet.text.Label(
        text="",
        font_name="Arial",
        font_size=13,
        x=10, y=window.height - 10,
        anchor_x="left", anchor_y="top",
        multiline=True, width=500,
        color=(255, 255, 255, 255),
    )

    shaders_dir = os.path.join(ROOT, "shaders")
    pipeline = init_pipeline(
        os.path.join(shaders_dir, "phong.vert"),
        os.path.join(shaders_dir, "phong.frag"),
    )

    camera = OrbitCamera(distance=2.6, camera_type="perspective")
    camera.theta = 0.9
    camera.phi = -0.5
    camera.update()

    world = SceneGraph(camera)
    build_static_scene(world, pipeline)
    build_cue_stick(world, pipeline)

    game = Game(world, pipeline)
    world.update()

    @window.event
    def on_resize(width, height):
        camera.resize(width, height)
        info_label.y = height - 10
        return pyglet.event.EVENT_HANDLED

    @window.event
    def on_draw():
        window.clear()
        glClearColor(0.02, 0.02, 0.05, 1.0)
        glEnable(GL_DEPTH_TEST)
        world.draw()
        glDisable(GL_DEPTH_TEST)
        info_label.draw()

    def can_aim():
        # No se reapunta mientras se carga potencia (evita que un micro-
        # movimiento de la mano al sostener el click mueva el taco justo
        # antes de soltar) ni mientras las bolas siguen en movimiento.
        return game.table_at_rest() and not game.cue.charging

    @window.event
    def on_mouse_motion(x, y, dx, dy):
        mouse_pos[0] = x
        mouse_pos[1] = y

    @window.event
    def on_mouse_drag(x, y, dx, dy, buttons, modifiers):
        mouse_pos[0] = x
        mouse_pos[1] = y
        if buttons & mouse.RIGHT:
            camera.phi += dx * 0.006
            camera.theta -= dy * 0.006

    @window.event
    def on_mouse_scroll(x, y, scroll_x, scroll_y):
        camera.distance = max(1.2, min(5.0, camera.distance - scroll_y * 0.15))

    @window.event
    def on_mouse_press(x, y, button, modifiers):
        if button == mouse.RIGHT:
            orbiting[0] = True
        if button == mouse.LEFT and game.table_at_rest():
            game.cue.start_charge()

    @window.event
    def on_mouse_release(x, y, button, modifiers):
        if button == mouse.RIGHT:
            orbiting[0] = False
        if button == mouse.LEFT and game.cue.charging:
            game.shoot()

    @window.event
    def on_key_press(symbol, modifiers):
        if symbol == pyglet.window.key.R:
            game.setup_balls()

    def update_aim():
        if not can_aim() or orbiting[0]:
            return
        cue_ball = game.balls[0]
        point = screen_to_table_point(camera, mouse_pos[0], mouse_pos[1], cue_ball.position[1])
        if point is None:
            return
        delta = point - cue_ball.position
        if abs(delta[0]) < 1e-6 and abs(delta[2]) < 1e-6:
            return
        game.cue.aim_yaw = np.arctan2(delta[2], delta[0])

    def update(dt):
        camera.update()
        update_aim()
        game.update(dt)
        world.update()
        update_cue_stick(world, game)

        state = "Cargando..." if game.cue.charging else ("Listo para tirar" if game.table_at_rest() else "Bolas en movimiento")
        info_label.text = (
            f"Puntaje: {game.score}/15\n"
            f"Potencia: {game.cue.power * 100:.0f}%\n"
            f"Estado: {state}\n"
            f"Mouse: apuntar | Click izq (mantener+soltar): disparar | Click der: orbitar camara | R: reiniciar"
        )

    clock.schedule_interval(update, 1 / 60)
    pyglet.app.run()
