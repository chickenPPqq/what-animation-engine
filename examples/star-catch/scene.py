"""A sleepy rooftop robot catches a little piece of the night sky."""
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path
from random import Random

import numpy as np

from engine.animation.acting import ArmPose, expression
from engine.animation.motion import jump_height, reaction
from engine.camera import Shot
from engine.characters.block import BlockActor
from engine.core import V, ease, roll
from engine.lighting.cinematic import CinematicLighting, Surface
from engine.scene import Scene

robot = BlockActor()
shader = Path(__file__).with_name("rooftop.glsl").read_text("utf-8")


def world(mesh):
    rng = Random(824)
    mesh.box(V(0, 5, -26), (100, 65, .2), 110)
    for row in range(3):
        for i in range(-15, 16):
            top = rng.uniform(-.5, 2) + row*1.25
            p = V(1.55*i + rng.random(), top, -6 - 4*row - rng.random())
            mesh.box(p - V(0, 7, 0), (1.46, 14, 1.9), 111, row)
            mesh.box(p + V(0, .12, 0), (.65, .24, .9), 111, row)
            if i % 3 == 0:
                mesh.rod(p, p + V(0, .96, 0), .024, 103)
                mesh.ball(p + V(0, .96, 0), .043, 112)
    mesh.box(V(0, -.1, 0), (17, .2, 6), 105)
    for i in range(-9, 10):
        mesh.box(V(i*.8, .5, -2.7), (.05, 1, .05), 103)
    for height in (.5, 1.):
        mesh.box(V(0, height, -2.7), (16, .055, .055), 103)
    def socket(j):
        return V(.29*j, 1.28 + .22*cos(j*pi/6), -2.66)

    for i in range(-25, 25):
        mesh.rod(socket(i), socket(i+1), .013, 103)
        mesh.ball(socket(i) - V(0, .058, 0), (.046, .063, .046), 112)


def star(mesh, center, angle, t):
    # Two faceted caps meet on the outline of the five-point star.
    r = roll(angle)
    outline = [r @ V(-sin(i*pi/5), cos(i*pi/5), 0) * (.32 if i%2 == 0 else .165)
               for i in range(11)]
    for side in (1, -1):
        tip = V(0, 0, .12*side)
        rim = np.array(outline[::side])
        mesh.add(center + np.array([rim, tip + .001*rim]), 106)
    for side in (-1, 1):
        blink = reaction(t, 3.8, 3.88, 4.04, 4.16) if side == 1 else 0.
        mesh.ball(center + r @ V(side*.066, .015, .09),
                  (.019, .04-.031*blink, .019), 107, R=r)
        mesh.rod(center + r @ V(0, -.045, .107),
                 center + r @ V(side*.035, -.026, .105), .009, 107)


def animate(mesh, t):
    notice = ease(.21, .52, t)
    track = ease(.36, 1.55, t)
    down = ease(1.56, 2.27, t)
    catch = ease(1.44, 2.09, t)
    dip = reaction(t, 2.28, 2.45, 2.46, 2.81)
    show = ease(2.67, 3.48, t)
    smile = ease(2.48, 3.04, t)
    blink = sum(reaction(t, b, b+.075, b+.105, b+.2) for b in (.11, 2.27, 4.22))
    mood = expression("sleepy").blend("surprised", notice).blend("focused", catch)
    mood = mood.blend("happy", smile)

    lift = .12 + .89*catch - .42*dip + .42*show
    left = ArmPose(lift=lift, bend=.12 + (pi/2-lift-.12)*catch,
                   spread=.14*(1-catch), sweep=.43*show)
    startle = reaction(t, .23, .51, .6, 1.23)
    right = ArmPose(lift=.12 + .28*startle, bend=.24 + .69*startle,
                    spread=.12 + 1.02*startle + .08*sin(5*t)**2)
    hands = robot.draw(mesh, V(0, 0, 0), 0, movement=0, left_arm=left, right_arm=right,
                       expression=mood, blink=blink, jump=jump_height(t-.34, .39, .16),
                       gaze=(notice*(1.7*track-.82)-.85*show, notice-1.92*down+.8*show),
                       head_turn=notice*(-.37+.79*track)-.34*show,
                       head_pitch=-.15+.47*notice-.58*down+.23*show,
                       head_bank=.125*startle-.13*smile)
    # At contact the forearm is horizontal. Local +Z is the top of the palm.
    palm = hands[1].point(z=.16+.32*cos(pi/5))
    flight = V(-.85+1.50*track, 3.29+.26*track+.37*sin(pi*track), .68)
    fall = min(1., max(0., (t-1.58)/.7))**2
    center = flight*(1-fall) + palm*fall
    angle = (1-fall)*(.26*sin(t*5) + 2*pi*(1-track))
    star(mesh, center, angle, t)
    mesh.uniforms.update(burst=tuple(center))
    rng = Random(310)
    for i in range(32):
        age = (t*1.25 + i/32) % 1
        a = rng.random()*2*pi
        sparkle = V(cos(a), sin(a), rng.uniform(-.65, .65))
        offset = sparkle*(.25 + age*(.53 + dip*.34))
        if t < 2.28:
            offset += V(-.62*age*(1-track), age*fall, 0)
        mesh.ball(center + offset, .003+.016*sin(pi*age)**2, 112, n=5, m=4)


shots = [
    Shot("wake", 0, [
        (0, (-.81, 2.45, 5.45), (-.29, 2.67, 0), 38),
        (.44, (-.29, 2.30, 5.53), (-.26, 2.7, 0), 39),
        (1.3, (.63, 2.03, 5.53), (.29, 2.72, 0), 38),
    ], shadow=((0, 1, 0), 8)),
    Shot("catch", 1.3, [
        (1.3, (2.66, 1.14, 6.25), (.15, 2.05, 0), 40),
        (2.75, (1.02, 1.84, 6.32), (.18, 1.89, 0), 39),
    ], shadow=((0, 1, 0), 8)),
    Shot("friends", 2.75, [
        (2.75, (1.49, 2.39, 5.81), (.21, 2.31, 0), 33),
        (5, (.23, 2.37, 5.36), (.09, 2.4, 0), 32),
    ], shadow=((0, 1, 0), 8)),
]
scene = Scene(5, shots, world, animate, music=0, shader=shader)

# Reuse the exact camera, animation and geometry for the lighting comparison.
# The star's position is already in mesh.uniforms["burst"] on every frame.
cinematic = replace(scene, lighting=CinematicLighting(
    surfaces={
        101: Surface(roughness=.34, metallic=.21, grain=.16),  # enamel
        102: Surface(roughness=.26, metallic=.37, grain=.17),  # brass
        103: Surface(roughness=.13, metallic=.08),             # glass
        105: Surface(roughness=.84, grain=.34, receive_actors=True),
    },
    key=(.83, .83, 1.14), fill=(.44, .54, .81), rim=(.46, .84, 1.34),
    point=(.83, .39, .075), softness=.082, halo_radius=.36,
))
