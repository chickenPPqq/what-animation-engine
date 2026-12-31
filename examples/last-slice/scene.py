"""The Last Slice. Two edits share every mark, performance, material and sound."""
from dataclasses import replace
from math import cos, pi, sin

import numpy as np

from engine.animation.acting import expression
from engine.animation.performance import Reach, stride
from engine.camera import Move, Shot, shoulder
from engine.characters.human import Human, PRESETS
from engine.core import V, ease, roll, rot, tilt
from engine.locations import garden
from engine.rooftop import stage
from engine.screenplay import compile_script

LENGTH = 9.6
START, FINISH, STEAL = 4., 5.8, 6.53
CRUST = V(0, 1.46, .65)
JET = Human(PRESETS["jet"])
IVY = Human(replace(PRESETS["ivy"], height=1., gear="none", top="fc4883"))
BASE = stage(compile_script("@location garden\n@pause 9.6"))
WHITE, RED, INK = 0xFFFAE1, 0xDE242B, 0x221934


def picnic(m):
    garden(m)
    for x in (6., 8., 10.):
        for z in range(-17, 6, 2):
            m.ball(V(x, .8+.7*cos(z), z), (2.1,2.8,2.), 202, .54+.4*sin(z))
    for s in (-1, 1):
        for z in (.62, 1.64):
            m.box(V(.91*s, .58, z), (.14, 1.16, .15), 204)
        m.box(V(0, .93, 1.12+s*.5), (2., .18, .09), 204)
    m.box(V(0, 1.14, 1.13), (2.31, .13, 1.45), 204)
    for i in range(17):
        for j in range(13):
            color = [0xFFF4CF, 0xFA857C, 0xD2293B][(i%2)+(j%2)]
            m.box(V((i-8)*.14, 1.21, .48+j*.14), (.14, .038, .14), 303, color)
            if j == 12:
                m.box(V((i-8)*.14, 1.09, 2.01), (.14, .24, .02), 303,
                      0xD2293B if i%2 else 0xFA857C)
    m.shape(V(0, 1.24, 1.13), [.001,.62,.78,.78,.64,.001],
            [0,0,.08,.105,.054,.054], 303, WHITE)
    m.shape(V(0, 1.24, 1.13), [.73,.755], [.098,.104], 304, 0x128688)
    for i in range(18):
        angle = i*2.4
        m.ball(V(.58*cos(angle), 1.31, 1.13+.54*sin(angle)), (.026,.012,.02), 303, 0xCC6B1A)
    # Bunting above the path.
    for z in (-7., -10.5):
        for i in range(-6, 7):
            x = i*.48
            y = 3.95+.067*x*x
            m.rod(V(x-.24,y-.03*x,z), V(x+.24,y+.03*x,z), .013, 304, WHITE)
            m.box(V(x,y-.126,z), (.23,.23,.02), 303,
                  [RED,0xFFC82F,0x19A7A8,WHITE][i%4], R=roll(.78))


def slice_mesh(m, p, R):
    def at(x,y,z):
        return p+R@V(x,y,z)
    # Tapered baked base, sauce and melted cheese.
    for y, h, color, scale in [(-.095,.104,0xCF651C,1.),(-.042,.038,RED,.985),
                               (-.018,.041,0xFFBB22,.957)]:
        rows = np.array([[[-w,y+b,z] for w,b in ((a,-h/2),(a,h/2),(-a,h/2),(-a,-h/2),(a,-h/2))]
                         for z,a in [(0,.50*scale),(1.07*scale,.005)]])
        m.add(rows[:, ::-1]@R.T+p, 304, color, closed=False)
    for i in range(-6, 7):
        m.ball(at(i*.076, .002, .026*(i/6)**2), (.123,.101,.107), 303,
               0xD76B1B if i%3 == 0 else 0xEC8526, R=R)
    for x,z in [(-.246,.205),(.192,.228),(-.048,.433),(.012,.706)]:
        m.ball(at(x,.012,z), (.117,.021,.117), 303, 0xB5151C, R=R)
        for i in range(5):
            m.ball(at(x+.065*cos(i*2.4),.032,z+.063*sin(i*2.4)), (.016,.006,.011), 303,
                   0xFF6641, R=R, n=7, m=4)
    for x,z in [(0,.17),(.141,.45),(-.16,.55),(-.07,.82),(-.284,.34)]:
        m.ball(at(x,.031,z), (.037,.012,.064), 303, 0x479522, R=R@rot(24*z))


def gull(m, t):
    age = t-STEAL
    up = ease(0, 1.22, age)
    approach = 1-ease(-1.04, 0, age)
    exit_right = ease(1.69, 2.77, age)
    point = CRUST+V(-.56*approach+.22*sin(4*age)*up+5*exit_right,
                    3.99*approach+2.10*up+.088*up*sin(12*age)+1.18*exit_right,
                    2.3*approach+.97*up+.88*exit_right)
    R = rot(.15+.96*exit_right)@roll(.09*sin(7*age))
    if age < 0:
        slice_mesh(m, CRUST, np.eye(3))
    else:
        swing = .84*ease(.19,.75,age)+.11*sin(10*age)*up
        slice_mesh(m, point, R@tilt(swing))
    if approach == 1 or exit_right == 1:
        return
    def orb(p, size, color, axes=np.eye(3)):
        m.ball(point+R@V(*p), size, 303, color, R=R@axes)
    orb((0,.29,-.47), (.37,.32,.56), 0x99BBD6)
    orb((0,.37,-.21), (.34,.385,.32), WHITE)
    for s in (-1, 1):
        flap = .9*cos(age*18+.43)
        for j in range(4):
            reach = .31+.037*j
            orb((s*(.27+reach*cos(flap)),.33+reach*sin(flap),-.30-.111*j),
                (.48-.048*j,.077,.102), 0x4582AC if j==3 else 0xB6D4EA, roll(s*flap))
        orb((s*.145,.403,.069), (.054,.074,.042), INK)
        orb((s*.145-.014,.427,.106), .014, WHITE)
        orb((s*.196,.300,.05), (.053,.026,.017), 0xFF9472)
        orb((s*.075,.737,-.23), (.053,.123,.062), 0x659AC5, roll(-s*.55))
    orb((0,.14,.045), (.142,.112,.17), 0xFF8B05)


def animate(m,t):
    m.uniforms.update(indoor=0., setTime=0., burst=(0.,-100.,0.))
    gull(m,t)
    glance = ease(1.19,1.52,t)-ease(3.55,3.92,t)
    dive = ease(5.36,5.88,t)-ease(6.84,7.28,t)
    shock = ease(6.55,6.79,t)
    for s,actor,name in [(-1,JET,"jet"),(1,IVY,"ivy")]:
        u = t-(.047 if s>0 else 0.)
        body = stride(10,10*(u-START)/(FINISH-START),True,1.)
        z = body.z-6.21
        windup = ease(3.37,3.89,u)-ease(3.89,4.22,u)
        body = replace(body, lean=body.lean+.24*windup+.27*dive,
                       bob=body.bob-.16*windup-.08*dive+.021*sin(4*u+s))
        face = expression("happy").blend("angry",ease(1.26,1.75,u))
        face = face.blend("surprised", shock).blend("guilty",ease(8.64,9.08,u))
        turn = -.15*s-.91*s*glance+.88*ease(8.25,9.04,u)
        turn += .60*s*(ease(1.94,2.26,u)-ease(3.53,3.85,u))
        pitch = -.19*(1-glance)-.32*dive+.48*ease(6.69,7.45,u)
        arms = {k:body.arm(k) for k in (-1,1)}
        arms[-s] = Reach(arms[-s], V(.44*s,1.45,.58), dive)
        actor.draw(m, V(s*.91,0,z), yaw=0., expression=face,
                   head_turn=turn, head_pitch=pitch, head_bank=.046*sin(5*u+s)-s*.10*glance,
                   gaze=(-s*(.31+.61*glance),pitch*1.7), blink=ease(0,.045,.084-abs(u-3.57)),
                   left_arm=arms[1], right_arm=arms[-1], body_pose=body, actor=name)



def shot(name, start, end, view, finish=None, moves=(), aperture=1., sd=.16):
    return Shot(name, start, [(start,*view),(end,*(finish or view))],
                location="garden", moves=moves, aperture=aperture, sd=sd,
                shadow=((0,1,-2), 10))


def edit():
    jet, ivy = (-.68,2.5,-6.21), (.91,2.5,-6.21)
    return [
        shot("slice",0,1.4, ((-.19,3.01,3.4),(0,1.43,1.04),44),
             ((.17,2.04,4.91),(0,1.93,-1.4),45),
             (Move("focus",.62,.57,11.),), 2.35),
        shot("challenge",1.4,2.1, shoulder(jet,ivy), aperture=2.2),
        shot("duel",2.1,3.73, ((0,2.53,-1.94),(-.73,2.48,-5.75),45),
             moves=(Move("snap",2.13,.24,1.40), Move("whip",2.73,.4,(.73,2.48,-5.75)),
                    Move("snap",3.16,.26,1.105)), aperture=1.6),
        shot("launch",3.73,4.46, ((.02,.28,-.66),(0,1.51,-6.21),58,-5),
             ((.09,.49,.12),(0,1.59,-4.32),62,0)),
        shot("race",4.46,5.7, ((-.31,1.68,3.55),(0,1.9,-4.8),49,3),
             ((.16,2.49,5.13),(0,1.79,.29),54,-2), (Move("dolly",4.53,1.05,-1.45),)),
        shot("impact",5.7,6.77, ((.03,2.88,4.49),(0,1.64,.87),47),
             moves=(Move("shake",5.81,.60,.79),Move("snap",6.23,.26,1.36)), aperture=1.68),
        shot("thief",6.77,8.52, ((0,2.,5.58),(0,1.84,.65),45),
             ((-.32,3.8,5.14),(0,3.67,1.75),42),
             (Move("snap",7.33,.57,1.13),), aperture=1.54, sd=.16),
        shot("too-late",8.52,LENGTH, ((.36,2.16,7.62),(0,2.51,0),44),
             moves=(Move("dolly",8.55,.93,.59),))
    ]


def make(after):
    cuts = edit() if after else [shot("master",0,LENGTH, ((0,3.35,8.53),(0,2.,-1.),46))]
    sounds = [(0.01,"wind"),(.1,"chime"),(1.49,"click"),(2.18,"thump"),(2.78,"pass"),
              (3.2,"thump"),(3.86,"pass"),(5.85,"thump"),(6.36,"pass"),(6.53,"catch"),
              (6.94,"spark"),(7.46,"chime"),(8.32,"pass"),(9.1,"click")]
    for i in range(10):
        sounds.extend((START+i*.18+dt,"sprint") for dt in (.02,.072))
    return replace(BASE, length=LENGTH, locations={"garden":picnic}, shots=cuts,
                   animate=animate, cues=tuple(sorted(sounds)), music=0.)


scene = {"before":make(False), "after":make(True)}
