"""Three views of a walking robot and a passing butterfly."""

from math import sin
from pathlib import Path

from engine.camera import Shot
from engine.characters.block import BlockActor
from engine.core import V, ease, roll
from engine.scene import Scene

robot = BlockActor()

shader = Path(__file__).with_name('garden.glsl').read_text('utf-8-sig')

def world(mesh):
    mesh.box(V(0, -.11, 0), (65, .18, 72), 106)
    for i in range(-10, 10):
        mesh.box(V(0, -.06, i*1.4), (3.35, .12, 1.373), 105)
        for side in (-1, 1):
            mesh.box(V(side*1.81, .02, i*1.4), (.24, .18, 1.37), 31)
            if i % 2:
                tree = V(side*3.4, 0, i*1.4)
                mesh.box(tree + V(0, .8, 0), (.31, 1.6, .31), 108)
                mesh.box(tree + V(0, 2.5, 0), (1.95, 2.4, 1.93), 106)
                mesh.box(tree + V(0, 3.84, 0), (1.24, .83, 1.23), 106)


    # Staggered beds keep the near edges moving against the distant trees.
    from random import Random
    rng = Random(12)
    for side in (-1,1):
        for j in range(38):
            z = j*.55-13
            x = side*rng.uniform(1.87,2.23)
            mesh.box(V(x,.16,z),(.46,rng.uniform(.34,.63),.62),110)
            for k in range(3):
                base = V(x+rng.uniform(-.21,.21),.27,z+rng.uniform(-.25,.25))
                mesh.box(base,(.07,.41,.09),111,R=roll(rng.uniform(-.6,.6)))
                if k == 1:
                    mesh.ball(base+V(0,.21,0),(.091,.075,.091),rng.choice([102,107,104]),n=7,m=5)
        for j in range(-3,3):
            post = V(side*2.09,0,j*4.8+.63)
            mesh.box(post+V(0,1.4,0),(.085,2.8,.085),103)
            mesh.box(post+V(0,2.88,0),(.29,.42,.29),112)
            mesh.box(post+V(0,3.11,0),(.425,.089,.425),103)
            mesh.box(post+V(0,2.66,0),(.35,.075,.35),103)
        for j in range(14):
            mesh.box(V(side*(j+1)*1.46,1,-16-rng.random()*3),(1.62,rng.uniform(4,12),2.8),113)

def animate(mesh, time, reach=1.22):
    distance = time * 1.28
    origin = V(0, 0, distance)
    crossing = ease(.7, 2.62, time)
    watching = ease(.6, 1, time) - ease(2.6, 3.22, time)
    wave = ease(2.28, 2.65, time) - ease(3.48, 3.9, time)
    mood = "focused" if time < .76 else "surprised" if time < 2.16 else "happy"
    robot.draw(mesh, origin, distance, expression=mood,
               blink=any(abs(time-t)<.065 for t in (.68, 2.12, 3.73)),
               head_turn=watching*(crossing-.5)*1.08,
               head_bank=.14*sin(time*4)*watching,
               wave=wave*(1+.094*sin(time*17)))
    insect = origin + V(reach*(2*crossing-1), 3.45+.095*sin(time*5), .78)
    mesh.ball(insect, (.04,.095,.046), 103)
    for side in (-1,1):
        wing = roll(side*(.75+.52*sin(time*27)))
        for span, size, angle in [(.126, .109, 0), (.081, .066, -.95)]:
            pose = wing @ roll(side*angle)
            center = insect + pose @ V(side*span,0,0)
            mesh.ball(center, (size,.079,.041), 103, R=pose)
            mesh.ball(center+V(0,0,.016), (size*.83,.064,.036), 107, R=pose)
            mesh.ball(center+V(0,0,.05), (.023,.022,.012), 112)


def angle(name, keys):
    return Shot(name, keys[0][0], [
        (t, (x,y,z+1.28*t), (ax,ay,1.28*t), fov)
        for t,x,y,z,ax,ay,fov in keys
    ], shadow=((0,1,2.5),13))

shots = [
    angle("approach", [
        (0, -1.57, .83, 7.1, -.16, 1.66, 41),
        (1.2, -.64, 1.37, 6.8, -.25, 1.99, 40)]),
    angle("encounter", [
        (1.2, -1.66, 2.55, 4.62, -.09, 2.64, 35),
        (1.7, -.78, 2.42, 4.62, .04, 2.71, 35),
        (2.2, .7, 2.28, 4.86, .32, 2.67, 37)]),
    angle("farewell", [
        (2.2, 1.55, 4.82, 6.12, .32, 2.06, 43),
        (4, .19, 2.36, 7.5, .18, 1.81, 41)])
]
scene = Scene(4, shots, world, animate, music=0, shader=shader)
