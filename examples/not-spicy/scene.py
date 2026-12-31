"""A pepper challenge. The emotion track is a regular screenplay."""
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path

from engine.animation.acting import ArmPose, expression
from engine.animation.emotions import emotion_at
from engine.animation.motion import reaction
from engine.animation.performance import Reach
from engine.camera import Move, Shot
from engine.characters.human import Human
from engine.core import V, ease, roll
from engine.creator import fitting_room
from engine.screenplay import compile_script, FPS

source = Path(__file__).parents[1]/"scripts/not-spicy.txt"
plan = compile_script(source.read_text("utf-8"))
jet = Human(plan.cast["jet"].look)
length = plan.frames/FPS


def pepper(m, hand, bite, chewed):
    root = hand+V(-.025,.068,.086)
    axis = roll(-.83*(1-bite))
    def at(u):
        return root+axis@V(-.49*u,.246*u+.113*sin(pi*u),-.10*u)
    m.rod(root,at(.24),.037,303,0x1C8529)
    for i in range(23):
        u = .2+i*.036
        if chewed and i >= 13:
            break
        r = .112*(1-((u-.28)/.74)**2)
        m.ball(at(u), (r,r*.95,r),303,0xE61313 if i>1 else 0x62BB21)
        if 3 < i < 12:
            m.ball(at(u)+V(0,r*.43,r*.88), (.018,.011,.012),305,0xFFAE59)


def animate(m,t):
    heat = ease(2.95,5.93,t)
    m.uniforms.update(burst=(0.,-100.,0.),studioTone=0.)
    mood = emotion_at(plan.emotions["jet"], t)
    bite = reaction(t,1.21,1.86,1.94,2.29)
    chew = reaction(t,1.9,2.02,2.51,2.84)
    panic = ease(5.63,5.89,t)
    sob = reaction(t,6.3,6.69,7.59,7.94)
    lift = reaction(t,-.2,.11,2.37,2.97)
    shiver = .052*heat*sin(30*t)
    nod = .081*chew*sin(24*t)
    head = -.065*lift+.05*sin(4*t)+.055*panic+.083*sob*sin(17*t)
    mood = replace(mood, mouth_height=mood.mouth_height+.034*chew*(1+sin(24*t)),
                   blush=max(mood.blush, .82*heat))
    target = V(.49+.126*(1-bite),1.78+.15*bite+.052*cos(4*t)*(1-bite),.514+.043*bite)
    arm = Reach(ArmPose(.21+panic*.33,.35+panic*.9,.16+panic*.28), target, lift)
    wave = panic*(.51+.47*sin(21*t))
    other = ArmPose(.29+.6*wave,.46+1.2*wave,.15+.37*wave)
    hands = jet.draw(m,V(0,0,0),expression=mood, face_time=t, head_turn=.13*sin(3*t)*(1-bite)+shiver,
                     head_pitch=head+nod, head_bank=.048*sin(5*t), gaze=(.61*lift,-.53*lift),
                     blink=max(reaction(t,1.86,1.94,2.01,2.12),reaction(t,4.43,4.51,4.55,4.61)),
                     left_arm=arm,right_arm=other)
    pepper(m,hands[1].center,bite,t>=1.9)
    # Steam rushes out from both ears as the heat builds.
    for side in (-1,1):
        for i in range(19):
            u = (t*1.9+i*.618)%1
            p = V(side*(.62+.34*u+.05*sin(13*u+i)),2.54+.89*u,.07*sin(i))
            m.air.emit(p,.055+.213*u,panic*.57*sin(pi*u),3,i/19)
        for i in range(15):
            u = (t*1.6+i*.49)%1
            p = V(side*(.47+.195*cos(9*i)+.19*u),1.73+1.76*u,.65+.11*sin(i))
            m.air.emit(p,.078,panic*sin(pi*u),4,i/15)


def close(name, start, z, height=2.39, moves=()):
    view = ((.04,height,z),(0,height,0),39)
    return Shot(name,start,[(start,*view),(length,*view)],moves=moves,aperture=1.7)


shots = [close("dare",0,5.6,2.22,(Move("dolly",.05,1.18,.55),)),
         close("bite",1.48,4.04,2.36,(Move("shake",1.9,.5,.5),)),
         close("suspicion",2.7,4.62,2.45,(Move("snap",3.55,.32,1.22),)),
         close("fine",4.7,5.05,2.32),
         close("regret",5.6,4.7,2.45,(Move("shake",5.62,.61,1.1),)),
         close("tears",6.3,5.67,2.29,(Move("dolly",6.35,1.44,.93),)),
         close("milk",7.9,4.22,2.44,(Move("snap",7.91,.22,1.12),))]
base = fitting_room()
# Change the studio's cool blue ring to hot red without recoloring the actor.
shader = base.shader.replace("if(k==310){", """
    float heat=smoothstep(2.95,5.93,tm);
    accent=mix(accent,vec3(1.76,.49,.065),heat);
    base=mix(base,vec3(.55,.025,.055),heat);
    if(k==310){""")
scene = replace(base, length=length, shots=shots, animate=animate, music=0.,
                shader=shader, cues=tuple(sorted(plan.cues+[(5.59,"rumble"),(6.4,"wind"),
                                                           (6.63,"spark"),(7.22,"spark")])))
words = [dict(s=a,e=b,w=text,hold=0.,height=.817,phrase=True) for a,b,text in [
    (.03,1.34,"Not spicy."),(3.69,4.57,"You okay?"),(4.73,5.55,"I'm fine."),
    (7.91,8.98,"MILK!")]]
