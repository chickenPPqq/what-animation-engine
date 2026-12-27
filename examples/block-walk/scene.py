"""A generic six-part character demonstrating the distance-driven gait."""

from math import asin, cos, pi, sin

from engine.animation.block_gait import foot_offsets
from engine.camera import Shot
from engine.core import V, tilt
from engine.scene import Scene


def world(mesh):
    mesh.box(V(0, -.075, 0), (32, .15, 32), 31)


def animate(mesh, time):
    distance = time * 1.45
    stride = .65
    root = V(0, 0, distance - 1.1)
    mesh.box(root + V(0, 1.69, 0), (.92, .96, .51), 35)
    mesh.box(root + V(0, 2.57, 0), (.84, .79, .77), 48)
    for side in (-1, 1):
        forward, lift = foot_offsets(distance, stride, .16, side)
        angle = -asin(forward)
        leg_rotation = tilt(angle)
        ankle_depth = .22 * abs(sin(angle))
        hip = root + V(side * .228, cos(angle) + lift + ankle_depth, 0)
        mesh.box(hip + leg_rotation @ V(0, -.5, 0), (.43, 1, .44), 35, R=leg_rotation)

        shoulder = root + V(side * .655, 2.13, 0)
        arm_rotation = tilt(side * .35 * sin(pi * distance / stride))
        mesh.box(shoulder + arm_rotation @ V(0, -.44, 0), (.36, .88, .47), 48, R=arm_rotation)


shot = Shot("walk", 0, [
    (0, (4.0, 2.6, 7.1), (0, 1.43, -1.1), 38),
    (1.9, (4.0, 2.6, 9.85), (0, 1.43, 1.65), 38),
], shadow=((0, 0, 0), 8))

scene = Scene(1.9, [shot], world, animate, music=0)
