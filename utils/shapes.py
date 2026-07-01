RED = [1, 0, 0]
GREEN = [0, 1, 0]
BLUE = [0, 0, 1]

CYAN = [0, 1, 1]
MAGENTA = [1, 0, 1]
YELLOW = [1, 1, 0]

WHITE = [1, 1, 1]
BLACK = [0, 0, 0]

GRAY = [0.5, 0.5, 0.5]
ORANGE = [1, 0.5, 0]
BROWN = [0.5, 0.25, 0]
LIGHT_BLUE = [0.5, 0.5, 1]
DARK_BLUE = [0, 0, 0.5]

Axes = {
    'position': [
        -10, 0, 0,
        10, 0, 0,
        0, -10, 0,
        0, 10, 0,
        0, 0, -10,
        0, 0, 10 ],
    'color': [
        *RED,
        *RED,
        *GREEN,
        *GREEN,
        *BLUE,
        *BLUE ]
}

Triangle = {
    'position': [
        -0.5, -0.5, 0.0,
         0.5, -0.5, 0.0,
         0.0,  0.5, 0.0],
    'uv': [
        0, 0,
        1, 0,
        0.5, 1],
    'normal': [ 0, 0, 1] * 3,
    'color': [
        *RED,
        *GREEN,
        *BLUE ],
}

Square = {
    'position': [
        -0.5, -0.5, 0.0,
         0.5, -0.5, 0.0,
         0.5,  0.5, 0.0,
        -0.5,  0.5, 0.0],
    'color': [
        *RED,
        *GREEN,
        *CYAN,
        *MAGENTA ],
    'uv': [
        0, 0,
        1, 0,
        1, 1,
        0, 1
    ],
    'normal':
        [0, 0, 1] * 4,
    'indices': [
        0, 1, 2,
        2, 3, 0 ]
}

Cube = {
    'position': [
        # Cara frontal    
       -0.5, -0.5, 0.5,  
        0.5, -0.5, 0.5,  
        0.5,  0.5, 0.5,  
       -0.5,  0.5, 0.5,  
        # Cara trasera    
        0.5, -0.5, -0.5, 
       -0.5, -0.5, -0.5, 
       -0.5,  0.5, -0.5, 
        0.5,  0.5, -0.5, 
        # Cara izquierda  
       -0.5, -0.5, -0.5, 
       -0.5, -0.5,  0.5, 
       -0.5,  0.5,  0.5, 
       -0.5,  0.5, -0.5, 
        # Cara derecha    
        0.5, -0.5,  0.5,
        0.5, -0.5, -0.5,
        0.5,  0.5, -0.5,
        0.5,  0.5,  0.5,
        # Cara superior   
       -0.5,  0.5,  0.5, 
        0.5,  0.5,  0.5, 
        0.5,  0.5, -0.5, 
       -0.5,  0.5, -0.5, 
        # Cara inferior   
        0.5, -0.5,  0.5,
       -0.5, -0.5,  0.5,
       -0.5, -0.5, -0.5,
        0.5, -0.5, -0.5 ],
    'color': [
        # Cara frontal
        *BLUE,
        *BLUE,
        *BLUE,
        *BLUE,
        # Cara trasera
        *YELLOW,
        *YELLOW,
        *YELLOW,
        *YELLOW,
        # Cara izquierda
        *CYAN,
        *CYAN,
        *CYAN,
        *CYAN,
        # Cara derecha
        *RED,
        *RED,
        *RED,
        *RED,
        # Cara superior
        *GREEN,
        *GREEN,
        *GREEN,
        *GREEN,
        # Cara inferior
        *MAGENTA,
        *MAGENTA,
        *MAGENTA,
        *MAGENTA ],
    'uv': [
        # Cara frontal
        0, 0,
        1, 0,
        1, 1,
        0, 1,
        # Cara trasera
        0, 0,
        1, 0,
        1, 1,
        0, 1,
        # Cara izquierda
        0, 0,
        1, 0,
        1, 1,
        0, 1,
        # Cara derecha
        0, 0,
        1, 0,
        1, 1,
        0, 1,
        # Cara superior
        0, 0,
        1, 0,
        1, 1,
        0, 1,
        # Cara inferior
        0, 0,
        1, 0,
        1, 1,
        0, 1 ],
    'normal': [
        # Cara frontal
        *([0, 0, 1]*4),
        # Cara trasera
        *([0, 0, -1]*4),
        # Cara izquierda
        *([-1, 0, 0]*4),
        # Cara derecha
        *([1, 0, 0]*4),
        # Cara superior
        *([0, 1, 0]*4),
        # Cara inferior
        *([0, -1, 0]*4) ],
    'indices': [
        # Cara frontal
        0, 1, 2,
        2, 3, 0,
        # Cara trasera
        4, 5, 6,
        6, 7, 4,
        # Cara izquierda
        8, 9, 10,
        10, 11, 8,
        # Cara derecha
        12, 13, 14,
        14, 15, 12,
        # Cara superior
        16, 17, 18,
        18, 19, 16,
        # Cara inferior
        20, 21, 22,
        22, 23, 20  ]
}

SquarePyramid = {
    'position': [
        # Cara frontal
        -0.5, -0.5,  0.5,
        0.5, -0.5,  0.5,
        0.0,  0.5,  0.0,
        # Cara trasera
        0.5, -0.5, -0.5,
       -0.5, -0.5, -0.5,
        0.0,  0.5,  0.0,
        # Cara izquierda
       -0.5, -0.5, -0.5,
       -0.5, -0.5,  0.5,
        0.0,  0.5,  0.0,
        # Cara derecha
        0.5, -0.5,  0.5,
        0.5, -0.5, -0.5,
        0.0,  0.5,  0.0,
        # Cara inferior
       -0.5, -0.5, -0.5,
        0.5, -0.5, -0.5,
        0.5, -0.5,  0.5,
       -0.5, -0.5,  0.5 ],
    'color': [
        # Cara frontal
        *BLUE,
        *BLUE,
        *GREEN,
        # Cara trasera
        *YELLOW,
        *YELLOW,
        *GREEN,
        # Cara izquierda
        *CYAN,
        *CYAN,
        *GREEN,
        # Cara derecha
        *RED,
        *RED,
        *GREEN,
        # Cara inferior
        *MAGENTA,
        *MAGENTA,
        *MAGENTA,
        *MAGENTA ],
    'uv': [
        # Cara frontal
        0, 0,
        1, 0,
        0.5, 1,
        # Cara trasera
        0, 0,
        1, 0,
        0.5, 1,
        # Cara izquierda
        0, 0,
        1, 0,
        0.5, 1,
        # Cara derecha
        0, 0,
        1, 0,
        0.5, 1,
        # Cara inferior
        0, 0,
        1, 0,
        1, 1,
        0, 1 ],
    'normal': [
        # Cara frontal
        *([0, 0, 1]*3),
        # Cara trasera
        *([0, 0, -1]*3),
        # Cara izquierda
        *([-1, 0, 0]*3),
        # Cara derecha
        *([1, 0, 0]*3),
        # Cara inferior
        *([0, -1, 0]*4) ],
    'indices': [
        # Cara frontal
        0, 1, 2,
        # Cara trasera
        3, 4, 5,
        # Cara izquierda
        6, 7, 8,
        # Cara derecha
        9, 10, 11,
        # Cara inferior
        12, 13, 14,
        14, 15, 12 ]
}


def make_sphere(stacks=14, slices=18):
    """Genera una UV-sphere de diametro 1 (radio 0.5) centrada en el origen."""
    import numpy as np

    position = []
    uv = []
    normal = []
    indices = []

    for i in range(stacks + 1):
        phi = np.pi * i / stacks  # 0 (polo +y) .. pi (polo -y)
        for j in range(slices + 1):
            theta = 2 * np.pi * j / slices  # 0 .. 2pi
            x = np.sin(phi) * np.cos(theta)
            y = np.cos(phi)
            z = np.sin(phi) * np.sin(theta)
            position += [x * 0.5, y * 0.5, z * 0.5]
            normal += [x, y, z]
            uv += [j / slices, i / stacks]

    for i in range(stacks):
        for j in range(slices):
            a = i * (slices + 1) + j
            b = a + slices + 1
            indices += [a, b, a + 1, a + 1, b, b + 1]

    return {"position": position, "uv": uv, "normal": normal, "indices": indices}


def make_disc(slices=24):
    """Genera un disco plano (radio 0.5) en el plano XZ, normal +Y."""
    import numpy as np

    position = [0.0, 0.0, 0.0]
    uv = [0.5, 0.5]
    normal = [0.0, 1.0, 0.0]
    indices = []

    for j in range(slices + 1):
        theta = 2 * np.pi * j / slices
        x = np.cos(theta) * 0.5
        z = np.sin(theta) * 0.5
        position += [x, 0.0, z]
        uv += [0.5 + x, 0.5 + z]
        normal += [0.0, 1.0, 0.0]

    for j in range(slices):
        indices += [0, j + 1, j + 2]

    return {"position": position, "uv": uv, "normal": normal, "indices": indices}

