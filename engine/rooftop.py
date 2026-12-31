"""Stage timed dialogue and actions with the bundled rooftop assets."""
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path
from runpy import run_path

from .animation.acting import ArmPose, expression
from .animation.motion import jump_height, reaction
from .camera import Shot
from .core import V, ease
from .effects.sparks import SparkBurst
from .physics import Ballistic, spring_response
from .screenplay import FPS


def cameras(plan):
    views = {
        "wide": [((1.7, 1.35, 6.84), (.19, 1.91, 0), 39),
                 ((.25, 1.51, 6.72), (.16, 1.83, 0), 39)],
        "portrait": [((-.18, 2.5, 5.93), (.19, 2.48, 0), 37),
                     ((.61, 2.35, 5.76), (.19, 2.48, 0), 37)],
        "sky": [((.82, 2.52, 6.63), (.14, 2.57, 0), 42),
                ((-.46, 2.41, 7.69), (0, 2.72, 0), 42)],
    }
    shots = []
    for i, (frame, kind) in enumerate(plan.cuts):
        end = plan.cuts[i+1][0] if i+1 < len(plan.cuts) else plan.frames
        a, b = views[kind]
        if end-frame < 24:
            b = a
        keys = [(frame/FPS, *a), (end/FPS, *b)]
        shots.append(Shot(f"{kind}-{i+1}", frame/FPS, keys, shadow=((0, 1, 0), 8)))
    return shots


def constellation(mesh, start, age):
    """Two streams trace opposite sides of a heart, then twinkle in place."""
    if age < .17:
        return
    progress = ease(.17, 1.78, age)
    for side in (-1, 1):
        for i in range(57):
            u = i/56
            a = pi*(1-u)
            y = (13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))/16
            target = V(side*.99*sin(a)**3, 4.38+.83*y, .16+.06*sin(3*a))
            travel = ease(0., .26, progress-.73*u)
            if travel <= 0:
                continue
            p = start*(1-travel)+travel*target
            p[0] += side*.37*sin(pi*travel)
            p[2] += .42*sin(pi*travel)
            pulse = .5+.5*cos(age*6+8*a)
            radius = .052+.027*pulse if i%4 else .13+.066*pulse
            mesh.air.emit(p, radius, .85*min(1., travel*5), 4, .22+.72*u)
            if travel >= 1 and i%4 == 0:
                mesh.ball(p, .024+.009*pulse, 112, n=7, m=5)


def stage(plan):
    # Only load the bundled stage, never a Python path from the screenplay.
    kit = run_path(str(Path(__file__).resolve().parents[1]/"examples/star-catch/scene.py"))
    contact = next((b.start+.7 for b in plan.beats if b.action == "catch"), None)
    mark = kit["mark"]
    drop = Ballistic((mark[0], 3.41, mark[2]), floor=mark[1], bounces=0)
    sparks = SparkBurst(mark+V(0, -.21, .16), count=70, seed=914, speed=3.4, floor=.02)
    cues = list(plan.cues)
    if contact is not None:
        previous = -1.
        for hit in sorted(p.hit_time for p, life, _, _ in sparks.particles if p.hit_time < life):
            if hit-previous > .065 and contact+hit < plan.frames/FPS:
                cues.append((contact+hit, "spark"))
                previous = hit

    def animate(mesh, t):
        age = t-contact if contact is not None else -100.
        grip = ease(-.67, -.06, age)
        present = ease(.32, 1.3, age)
        mood = expression("happy" if age > 0 else "neutral")
        surprise = wave = jump = wink = 0.
        wishing = -1.
        for beat in plan.beats:
            if not beat.start <= t < beat.end:
                continue
            dt = t-beat.start
            u = dt/(beat.end-beat.start)
            weight = reaction(u, 0., .16, .77, 1.)
            if beat.speaker == "robot":
                mood = mood.blend(beat.action, weight)
                if beat.action == "surprised":
                    surprise = weight
                    jump = jump_height(dt, .36, .13)
            elif beat.action == "wink":
                wink = reaction(u, .14, .21, .32, .4)
            elif beat.action == "jump":
                jump = jump_height(dt, .49, .38)
            elif beat.action == "wave":
                wave = weight*(1.+.12*sin(19*dt))
            elif beat.action == "wish":
                wishing = dt
                wave = .61*reaction(dt, 1., 1.6, 2.18, 2.7)
            break

        look_up = ease(.35, 1.42, wishing)
        blink = max(reaction(t%2.7, .72, .79, .82, .9),
                    reaction(wishing, 0., .11, .45, .55))
        recoil = spring_response(age, drop.impact_speed*1.83, frequency=2.34, damping=.52)
        lift = .12+.89*grip-recoil+.42*present
        left = ArmPose(lift, .12+(pi/2-lift-.12)*grip, .13*(1-grip), .10*present)
        right = ArmPose(.12+.24*surprise, .18+.52*surprise,
                        .16+.72*surprise+2.13*wave+.055*sin(4*t))
        focused = ease(-.5, .02, age)
        hands = kit["robot"].draw(mesh, V(0, 0, 0), 0, movement=0, jump=jump,
                                 expression=mood.speaking(plan.dialogue.opening("robot", t)),
                                 gaze=(.63-.49*present, .64-1.22*focused+.36*present+.31*look_up),
                                 head_pitch=.19-.43*focused+.17*present+.37*look_up,
                                 head_turn=.26-.19*present, head_bank=.075*sin(3*t)-.12*surprise,
                                 left_arm=left, right_arm=right, blink=blink)
        if age >= 0:
            star = hands[1].point(z=.16+.32*cos(pi/5))
            sparks.emit(mesh.air, age)
        elif age >= -drop.hit_time:
            star = drop.at(age+drop.hit_time)
        else:
            hover = V(.61+.087*sin(4*t), 3.13+.102*cos(5*t), .62)
            snap = ease(-.87, -drop.hit_time, age)
            star = hover*(1-snap)+V(*drop.origin)*snap
        kit["star"](mesh, star, .14*sin(t*5)*(1-grip), t, plan.dialogue.opening("star", t), wink=wink)
        mesh.uniforms.update(burst=tuple(star))
        for i in range(12):
            angle = i*2.4+t*.86
            p = star + V(.43*cos(angle), .39*sin(angle), .13*sin(i))
            mesh.air.emit(p, .091, sin(t*3+i)**2, 4, i/12)
        constellation(mesh, star, wishing)

    return replace(kit["cinematic"], length=plan.frames/FPS, shots=cameras(plan),
                   animate=animate, cues=tuple(sorted(cues)))
