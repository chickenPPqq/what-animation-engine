"""A tracking shot with a walking robot and a passing butterfly."""

from math import pi, sin

from engine.camera import Shot
from engine.characters.block import BlockActor
from engine.core import V, ease, roll
from engine.scene import Scene

robot = BlockActor()
shader = """
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    if(k==101)col=vec3(.07,.71,.68);
    if(k==102)col=vec3(1.,.55,.09);
    if(k==103)col=vec3(.075,.117,.2);
    if(k==104)col=vec3(.89,1.,.92);
    if(k==105)col=vec3(.96,.82,.61);
    if(k==106)col=vec3(.23,.56,.43);
    if(k==107)col=vec3(.99,.28,.29);
    if(k>=101 && k<=107 && k!=104)col*=.88+.18*n.y-.09*n.x;
}
"""


def world(mesh):
    mesh.box(V(0, -.11, 0), (65, .18, 72), 106)
    for i in range(-10, 10):
        mesh.box(V(0, -.06, i*1.4), (3.35, .12, 1.373), 105)
        for side in (-1, 1):
            mesh.box(V(side*1.81, .02, i*1.4), (.24, .18, 1.37), 31)
            if i % 2:
                tree = V(side*3.4, 0, i*1.4)
                mesh.box(tree + V(0, .8, 0), (.31, 1.6, .31), 103)
                mesh.box(tree + V(0, 2.5, 0), (1.95, 2.4, 1.93), 106)
                mesh.box(tree + V(0, 3.84, 0), (1.24, .83, 1.23), 106)


def animate(mesh, time):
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
    insect = origin + V(-1.96+3.92*crossing, 3.27+.205*sin(time*5), .78)
    mesh.ball(insect, (.04,.095,.046), 103)
    for side in (-1,1):
        wing = roll(side*(.65+.54*sin(time*29)))
        mesh.ball(insect + wing @ V(side*.10,0,0), (.124,.056,.094), 107, R=wing)


shot = Shot("walk", 0, [
    (t, (.35, 2.1, 7.75+1.28*t), (0, 1.79, 1.28*t), 40)
    for t in (0, 4)
], shadow=((0, 1, 2.5), 13))
scene = Scene(4, [shot], world, animate, music=0, shader=shader)
