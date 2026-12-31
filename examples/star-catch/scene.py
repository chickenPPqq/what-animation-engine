"""A sleepy rooftop robot catches a little piece of the night sky."""
from dataclasses import replace
from functools import partial
from math import cos, pi, sin
from pathlib import Path
from random import Random

import numpy as np

from engine.animation.acting import ArmPose, expression
from engine.animation.motion import jump_height, reaction
from engine.audio.dialogue import Dialogue
from engine.camera import Shot
from engine.characters.block import BlockActor
from engine.core import Mesh, V, ease, lathe, roll
from engine.effects.sparks import SparkBurst
from engine.lighting.cinematic import CinematicLighting, Surface
from engine.physics import Ballistic, spring_response
from engine.scene import Scene

robot = BlockActor()
shader = Path(__file__).with_name("rooftop.glsl").read_text("utf-8")


def skyline():
    rng = Random(824)
    for row in range(3):
        for i in range(-15, 16):
            top = rng.uniform(-.5, 2) + row*1.25
            p = V(1.55*i + rng.random(), top, -6 - 4*row - rng.random())
            yield row, i, p


def socket(j):
    return V(.29*j, 1.28 + .22*cos(j*pi/6), -2.66)


def world(mesh):
    mesh.box(V(0, 5, -26), (100, 65, .2), 110)
    for row, i, p in skyline():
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
    for i in range(-25, 25):
        mesh.rod(socket(i), socket(i+1), .013, 103)
        mesh.ball(socket(i) - V(0, .058, 0), (.046, .063, .046), 112)


def cinematic_world(mesh):
    """Layer the skyline and garden details over the original roof."""
    world(mesh)
    rng = Random(418)
    for row, i, p in skyline():
        if abs(i) > 9:
            continue
        mesh.box(p, (1.51, .078, 1.96), 113, row)
        if i % 3 == 0:
            for y, length in ((.61, .37), (.77, .26)):
                mesh.box(p + V(0, y, 0), (length, .032, .04), 113, row)
        elif (i+row) % 3 == 1:
            # Water towers with a tapered cap and a retaining band.
            tank = p + V(.13, .23, 0)
            mesh.add(tank + lathe([.21, .24, .24, .28, .012], [0, .06, .49, .50, .69], 13),
                     113, row)
            mesh.add(tank + lathe([.248, .248], [.12, .16], 13), 114)
        else:
            mesh.box(p + V(.08, .31, 0), (.48, .16, .66), 113, row)
            mesh.box(p + V(.08, .36, .34), (.39, .027, .02), 114, rng.random())

    # Setbacks and roof lights on the distant high rises.
    for i, height, tiers in [(-9, 5.8, 1), (-6, 6.6, 3), (-4, 5.2, 1),
                             (-2, 3.25, 0), (2, 3.74, 0), (4, 6.4, 2),
                             (7, 5.3, 1), (9, 7.1, 2)]:
        p = V(i*1.86, height, -18.7+rng.random())
        mesh.box(p-V(0, 5, 0), (1.84, 10, 2), 111, 3)
        for j in range(tiers):
            span = 1.6-.44*j
            mesh.box(p+V(0, .24+.48*j, 0), (span, .48, span), 113, 3)
            mesh.box(p+V(0, .44+.48*j, 0), (span+.03, .052, span+.03), 114, .25*(i%5))
        if tiers >= 2:
            cap = p + V(0, .48*tiers, 0)
            mesh.rod(cap, cap + V(0, .6, 0), .024, 113, 3)
            mesh.ball(cap + V(0, .6, 0), .041, 114, 1)

    mesh.box(V(0, .087, -2.72), (16, .174, .32), 115)
    mesh.box(V(0, .18, -2.72), (16, .04, .36), 116)
    for i in range(-7, 8):
        mesh.box(V(i*.8, .25, -2.7), (.118, .11, .12), 116)
        mesh.box(V(i*.8, 1.01, -2.7), (.09, .055, .092), 116)
        mesh.rod(socket(i)-V(0, .045, 0), socket(i), .027, 115)

    # Keep the center of the frame clear around the feet.
    for side in (-1, 1):
        base = V(side*1.95, 0, -1.89)
        mesh.box(base+V(0, .172, 0), (1.31, .334, .59), 115)
        mesh.box(base+V(0, .326, 0), (1.36, .067, .63), 116)
        mesh.box(base+V(0, .369, 0), (1.25, .03, .52), 113)
        for i in range(46):
            root = base + V(rng.uniform(-.56,.56), .37, rng.uniform(-.17,.17))
            length = rng.uniform(.16, .37)
            pose = roll(rng.uniform(-1.08, 1.08))
            tip = root + pose @ V(0, length, 0)
            mesh.ball((root+tip)*.5, (.056, length*.55, .045), 117, rng.random(),
                      R=pose, n=7, m=5)
        for i in range(9):
            root = base + V(-.52+.13*i, .37, rng.uniform(-.09, .11))
            tip = root + V(rng.uniform(-.06,.06), rng.uniform(.30,.54), .02)
            mesh.rod(root, tip, .012, 117, .66, n=6)
            tone = rng.random()
            for j in range(5):
                a = 2*pi*j/5
                mesh.ball(tip + V(.048*cos(a), .048*sin(a), 0), (.036, .035, .03),
                          118, tone, n=6, m=4)
            mesh.ball(tip + V(0, 0, .024), .034, 118, 1, n=6, m=4)


def star(mesh, center, angle, t, opening=0., *, wink=None):
    # Two faceted caps meet on the outline of the five-point star.
    r = roll(angle)
    outline = [r @ V(-sin(i*pi/5), cos(i*pi/5), 0) * (.32 if i%2 == 0 else .165)
               for i in range(11)]
    for side in (1, -1):
        tip = V(0, 0, .12*side)
        rim = np.array(outline[::side])
        mesh.add(center + np.array([rim, tip + .001*rim]), 106)
    for side in (-1, 1):
        blink = (reaction(t, 3.8, 3.88, 4.04, 4.16) if wink is None else wink) if side == 1 else 0.
        mesh.ball(center + r @ V(side*.066, .015, .09),
                  (.019, .04-.031*blink, .019), 107, R=r)
        mesh.rod(center + r @ V(0, -.045, .107),
                 center + r @ V(side*.035, -.026, .105), .009, 107)
    if opening > .01:
        mesh.ball(center + r @ V(0, -.048, .113),
                  (.042, .009+.038*opening, .014), 107, R=r)


def actor_pose(mesh, t, recoil, opening=None):
    notice = ease(.21, .52, t)
    track = ease(.36, 1.55, t)
    down = ease(1.56, 2.27, t)
    catch = ease(1.44, 2.09, t)
    show = ease(2.67, 3.48, t)
    smile = ease(2.48, 3.04, t)
    blink = sum(reaction(t, b, b+.075, b+.105, b+.2) for b in (.11, 2.27, 4.22))
    mood = expression("sleepy").blend("surprised", notice).blend("focused", catch)
    mood = mood.blend("happy", smile)
    if opening is not None:
        mood = mood.speaking(opening)

    lift = .12 + .89*catch - recoil + .42*show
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
    return hands[1].point(z=.16+.32*cos(pi/5))


def animate(mesh, t):
    track = ease(.36, 1.55, t)
    dip = reaction(t, 2.28, 2.45, 2.46, 2.81)
    palm = actor_pose(mesh, t, .42*dip)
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

# Keep the actor, timing and cameras identical across both environments.
# The star's position is already in mesh.uniforms["burst"] on every frame.
cinematic = replace(scene, world=cinematic_world, lighting=CinematicLighting(
    surfaces={
        101: Surface(roughness=.34, metallic=.21, grain=.16),  # enamel
        102: Surface(roughness=.26, metallic=.37, grain=.17),  # brass
        103: Surface(roughness=.13, metallic=.08),             # glass
        105: Surface(roughness=.84, grain=.34, receive_actors=True),
    },
    key=(.83, .83, 1.14), fill=(.44, .54, .81), rim=(.46, .84, 1.34),
    point=(.83, .39, .075), softness=.082, halo_radius=.36,
))


# Derive the drop plane from the actual hand pose and the contact points of the star.
CONTACT = 2.28
mark = actor_pose(Mesh(), CONTACT, 0.)
drop = Ballistic((mark[0], 3.55, mark[2]), floor=mark[1], bounces=0)
release = CONTACT-drop.hit_time
sparks = SparkBurst(mark+V(0, -.21, .16), count=84, seed=914, speed=3.4,
                    lifetime=1.62, floor=.018, restitution=.52)


def approach(t):
    if t >= release:
        return drop.at(t-release)
    u = ease(.36, 1.55, t)
    return V(-.85+1.50*u, 3.29+.26*u+.37*sin(pi*u), .68+(mark[2]-.68)*u)


def animate_physics(mesh, t, dialogue=None):
    age = t-CONTACT
    # Convert the incoming vertical speed into a short angular impulse.
    recoil = spring_response(age, drop.impact_speed*1.83, frequency=2.34, damping=.52)
    palm = actor_pose(mesh, t, recoil, dialogue.opening("robot", t) if dialogue else None)
    center = approach(t) if age < 0 else palm
    angle = (1-ease(release, CONTACT, t))*(.26*sin(t*5)+2*pi*(1-ease(.36, 1.55, t)))
    star(mesh, center, angle, t, dialogue.opening("star", t) if dialogue else 0.)
    mesh.uniforms.update(burst=tuple(center))
    # Sample earlier world positions so the trail stays behind when the star turns.
    for i in range(34):
        lag = (i+1)*.012
        if t-lag >= CONTACT:
            continue
        u = lag/.42
        p = approach(t-lag)+V(.15*sin(i*2.4), .16*cos(i*2.4), -.14)*u
        mesh.air.emit(p, .115-.061*u, .71*(1-u), 4, u)
    sparks.emit(mesh.air, age)
    # A few glints stay close to the star after the impact sparks fade.
    for i in range(13):
        phase = (t*.83+i/13) % 1
        angle = i*2.4+t*.85
        delta = V(.43*cos(angle), .4*sin(angle), .16*sin(i*1.73))
        mesh.air.emit(center+delta*(.87+.32*phase), .047+.06*sin(i*3.7)**2,
                      sin(pi*phase)**2, 4, i/13)


# Keep the roof in view for the first bounce, then cut in for the wink.
physics = replace(cinematic, animate=animate_physics, shots=[
    shots[0],
    replace(shots[1], keys=[
        shots[1].keys[0],
        (2.28, (1.52, 1.56, 6.55), (.22, 1.73, 0), 39),
        (3.36, (.42, 1.12, 6.72), (.21, 1.57, 0), 37),
    ]),
    replace(shots[2], start=3.36, keys=[
        (3.36, (1.19, 2.39, 5.81), (.21, 2.31, 0), 33),
        shots[2].keys[-1],
    ]),
])


def dialogue_scene(folder):
    """Return the voiced scene and the same timeline used to animate its mouths."""
    lines = Dialogue(physics.length)
    for at, actor, clip in ((.055, "star", "catch"), (.88, "robot", "wait"),
                            (2.465, "robot", "gotcha"), (3.62, "star", "wish")):
        lines.add_file(actor, at, folder / f"{clip}.wav", gain=.62)
    cues = [(0., "wind"), (.31, "click"), (1.99, "pass"), (CONTACT, "catch"),
            (CONTACT+.022, "chime"), (3.86, "chime")]
    # Thin the hits into distinct audible taps, all at actual landing times.
    previous = -1.
    for hit in sorted(path.hit_time for path, life, _, _ in sparks.particles if path.hit_time < life):
        if hit-previous > .058:
            cues.append((CONTACT+hit, "spark"))
            previous = hit
    return replace(physics, animate=partial(animate_physics, dialogue=lines),
                   cues=tuple(sorted(cues))), lines
