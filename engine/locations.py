"""Static sets for the screenplay stage. All sets share the same floor and marks."""
from math import cos, sin
from random import Random

from .core import V, roll


def garden(mesh):
    rng = Random(812)
    mesh.box(V(0, 4, -27), (100, 65, .1), 201)
    mesh.box(V(0, -.16, 0), (55, .25, 55), 202)
    mesh.box(V(0, -.07, 0), (5.7, .14, 24), 203)
    for i in range(-6, 7):
        mesh.ball(V(3*i, -.5, -17), (4, rng.uniform(2.8, 6), 3), 202, .5)
    for side in (-1, 1):
        for i in range(6):
            base = V(side*(3.17+.26*sin(i)), 0, 1-2.7*i)
            crown = base + V(.12*side, 3.82+.4*sin(i), 0)
            mesh.rod(base, crown, .22, 204)
            for j in range(9):
                p = crown+V(1.1*cos(2.4*j), rng.uniform(-.75, .75), 1.12*sin(2.4*j))
                mesh.rod(crown-V(0, 1.94, 0), p, .083, 204)
                mesh.ball(p, (1.08, .76, 1.04), 205, rng.random(), n=9, m=6)
        for i in range(46):
            p = V(side*rng.uniform(2.35, 2.96), .13, rng.uniform(-10, 3))
            mesh.ball(p, (.58, rng.uniform(.31, .63), .54), 202, rng.random(), n=8, m=5)
            p += V(-side*.42, rng.uniform(.26, .58), .03)
            mesh.rod(p-V(0, .39, 0), p, .017, 202, n=5)
            for j in range(5):
                mesh.ball(p+V(.074*cos(j*1.257), .074*sin(j*1.257), 0), .064, 205, i%2, n=6, m=4)
            mesh.ball(p+V(0, 0, .044), .053, 112, n=6, m=4)


def pier(mesh):
    rng = Random(34)
    mesh.box(V(0, 5, -36), (120, 65, .1), 210)
    mesh.box(V(0, -.79, -7), (95, .2, 57), 211)
    for i in range(-7, 8):
        mesh.ball(V(i*4, -1., -25), (5, rng.uniform(.86, 3.3), 4), 212, rng.random())
    for i in range(-6, 12):
        mesh.box(V(0, -.073, i*.38), (6.3, .146, .369), 213, rng.random())
        for side in (-1, 1):
            mesh.ball(V(side*2.88, .001, i*.38), (.03, .008, .03), 103, n=7, m=4)
    for i in range(-2, 3):
        base = V(i*1.49, 0, -2.29)
        mesh.rod(base-V(0, 1.4, 0), base+V(0, .82, 0), .112, 204)
        for h in (.57, .61, .65):
            mesh.rod(base+V(0, h, 0), base+V(0, h+.036, 0), .123, 214)
        mesh.ball(base+V(0, .88, 0), .094, 112)
        if i < 2:
            last = base+V(0, .6, 0)
            for j in range(1, 15):
                p = base+V(j*1.49/14, .6-.29*sin(j*3.14159/14), 0)
                mesh.rod(last, p, .027, 214, n=6)
                last = p
    # Beacon tower and its lantern room on the headland.
    p = V(-3.8, 0, -11)
    mesh.ball(p-V(0, 1, 0), (3.6, 1.85, 2.6), 212)
    for i in range(7):
        mesh.rod(p+V(0, .8*i, 0), p+V(0, .8*(i+1), 0), .86-.056*i, 215 if i%2 else 214)
    mesh.rod(p+V(0, 5.6, 0), p+V(0, 5.76, 0), .82, 212)
    mesh.rod(p+V(0, 5.76, 0), p+V(0, 6.53, 0), .44, 112)
    for i in range(6):
        a = p+V(.52*cos(i*1.047), 5.73, .52*sin(i*1.047))
        mesh.rod(a, a+V(0, .8, 0), .046, 212)
    mesh.ball(p+V(0, 6.54, 0), (.73, .37, .73), 215)
    mesh.box(p+V(0, 7.15, 0), (.062, .85, .062), 212)
    mesh.box(p+V(.33, 7.44, 0), (.64, .27, .04), 215, R=roll(.14))
