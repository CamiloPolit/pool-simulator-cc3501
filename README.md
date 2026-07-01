# Pool - Version simplificada (CC3501)

Este proyecto incluye su propia copia de `utils/`,
`grafica/` y `shaders/` (tomados y adaptados de `CC3501/utils`,
`CC3501/grafica` y `CC3501/auxiliares/aux10/shaders`, que son las utilidades del curso).

## 1) Componentes del menu tecnico que se intentaron implementar

### Fisica, Colisiones e Interaccion (Max 4.0 pts)

- [x] **Sistema de Colisiones (2.0 pts)**
  - Colision bola-bola: esfera-esfera (`utils/colliders.py: Sphere`),
    resuelta como choque elastico de masas iguales (se intercambia la
    componente normal de la velocidad) + correccion posicional para
    deshacer el solapamiento. Ver `physics.py: resolve_ball_ball()`.
  - Colision bola-banda: las 4 bandas de la mesa se modelan como `AABB`
    (`utils/colliders.py: AABB`) registradas en un `CollisionManager`
    compartido con las bolas (mismo patron que el auxiliar de colisiones
    jugador-vs-bloques). Ver `table.py: CUSHIONS / build_cushion_colliders()`
    y `physics.py: resolve_ball_cushions()`.
- [x] **Cinematica / Gravedad / Fisicas (2.0 pts)**
  - Integracion de movimiento por metodo de Euler (`position += v*dt`).
  - Friccion de rodadura: desaceleracion constante que frena las bolas
    hasta detenerlas.
  - Gravedad real (`v += g*dt`) aplicada a la caida de una bola cuando
    entra a un agujero, hasta que desaparece de la mesa.
  - Ver `physics.py: integrate()`, `GRAVITY`, `ROLLING_FRICTION`.
- [x] **Interaccion con el Entorno / Plataformas (2.0 pts)**
  - Las bandas (`AABB`) actuan como el "entorno" que contiene y rebota a
    las bolas, igual que el patron jugador-vs-plataformas/bloques de los
    auxiliares (`aux10`). Los agujeros son zonas de captura que
    interactuan con las bolas via gravedad (ver punto anterior).

### Iluminacion (Max 4.0 pts)

- [x] **Modelo de iluminacion Phong/Blinn-Phong (2.0 pts)**
  - `shaders/phong.frag` implementa Blinn-Phong para luz direccional y puntual.
- [x] **Luces posicionales, Point Light (2.0 pts)**
  - Nodo `"table_lamp"`: una `PointLight` ubicada sobre el centro de la
    mesa (lampara colgante), con atenuacion. Ver
    `main.py: build_static_scene()`.
- [x] **Multiples fuentes de luz (2.0 pts)**
  - Hay 2 luces activas simultaneamente: la `PointLight` (`"table_lamp"`)
    y una `DirectionalLight` (`"sun"`) atenuada que aporta luz ambiental
    de relleno.

### Modelos, Mallas y Entorno (Max 4.0 pts)

- [x] **Manejo de materiales diferenciados (2.0 pts)**
  - Cada elemento (bolas, superficie de tela, bandas de madera, agujeros) usa su propio
    `utils.drawables.Material` con diffuse/ambient/specular/shininess
    distintos.

Puntaje estimado de esta categoria: **2.0 / 4.0 pts** (solo materiales).

## 2) Suma de puntos estimada

| Categoria                         | Estimado |
|-----------------------------------|----------|
| Fisica, Colisiones e Interaccion  | 4.0 / 4.0 |
| Iluminacion                       | 4.0 / 4.0 |
| Modelos, Mallas y Entorno         | 2.0 / 4.0 |
| **TOTAL ESTIMADO**                | **10 / 6** (con 6 puntos se alcanza la calificacion maxima) |

Esta es una autoevaluacion basada en la tabla de puntajes entregada por el
curso; la nota final depende del criterio del equipo docente al revisar el
codigo.

## 3) Controles

| Input                          | Accion |
|---------------------------------|--------|
| Mouse (mover, sin arrastrar)     | Apuntar. El taco siempre apunta hacia el punto de la mesa bajo el cursor. |
| Click izquierdo (mantener)       | Cargar potencia del tiro. |
| Click izquierdo (soltar)         | Disparar la bola blanca en la direccion apuntada, con la potencia cargada. |
| Click derecho + arrastrar        | Orbitar la camara alrededor de la mesa. |
| Rueda del mouse                  | Zoom in / out. |
| Tecla `R`                        | Reiniciar la partida (nuevo rack de 15 bolas + bola blanca). |

Solo se puede apuntar y disparar cuando todas las bolas estan detenidas (no
se puede tirar mientras hay bolas en movimiento).

## 4) Pasos para ejecutar el programa

El proyecto trae su **propio entorno virtual** (`.venv`), No es necesario tocar ni activar nada fuera de esta
carpeta. Todos los comandos se ejecutan parados en la raiz del proyecto
(esta misma carpeta), sin necesidad de hacer `cd`.

**a) Activar el entorno virtual del proyecto:**

```bash
source .venv/bin/activate
```

**b) Ejecutar el juego:**

```bash
python main.py
```

**Alternativa sin activar el venv** (llamando directo al interprete):

```bash
./.venv/bin/python3 main.py
```

**Si el venv no existe o se quiere recrear** (por ejemplo, tras clonar el
proyecto en otra maquina), se puede generar de nuevo con
`requirements.txt`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## 5) Uso de IA

Se utilizo IA como apoyo durante el desarrollo, especificamente para:

- Entender en detalle como funcionan las utilidades del curso (`utils/colliders.py`,
  `utils/scene_graph.py`, `utils/camera.py`, `utils/drawables.py`) y como estaban
  implementadas en los auxiliares (por ejemplo el manejo de colisiones AABB del
  auxiliar `aux10`), para poder replicar ese mismo patron en este proyecto.
- Definir las ecuaciones necesarias para resolver las colisiones elasticas
  bola-bola (descomposicion de la velocidad en componente normal/tangencial y
  el intercambio de la componente normal para masas iguales).
- Ajustar los parametros de iluminacion (atenuacion `linear`/`quadratic` de la
  `PointLight` sobre la mesa), dado que la mesa es pequeña en comparacion a
  los valores por defecto usados en los auxiliares del curso.
- Calcular la formacion matematica del rack triangular de las 15 bolas
  (`main.py: rack_positions()`): filas de 1,2,3,4,5 bolas con el espaciado
  `sqrt(3)/2` entre filas para que queden perfectamente pegadas en triangulo.
- Diseñar el sistema de apuntado con el mouse (`main.py: screen_to_table_point()`
  / `update_aim()`): se detecto que un primer enfoque basado en acumular el
  movimiento relativo del mouse (`dx`) fallaba al girar en circulos completos
  (el taco llegaba a un limite y se devolvia), y se reemplazo por un
  raycasting desde la camara hacia el plano de la mesa, de forma que el taco
  apunte siempre directo hacia donde esta el cursor.
