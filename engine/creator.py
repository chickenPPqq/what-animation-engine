"""The fitting room shared by the desktop character creator and its demo."""
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path

from .animation.acting import ArmPose, expression
from .animation.motion import jump_height, reaction
from .camera import Shot
from .characters.human import Human, PRESETS
from .core import V, ease
from .rooftop import stage
from .screenplay import compile_script


def studio(mesh):
    mesh.box(V(0, 1, -3.6), (40, 28, .1), 310)
    mesh.box(V(0, -.38, 0), (44, .1, 25), 311)
    mesh.rod(V(0, -.32, 0), V(0, -.01, 0), 1.47, 312, n=97)
    mesh.rod(V(0, -.19, 0), V(0, -.147, 0), 1.48, 313, n=97)
    mesh.rod(V(0, -.05, 0), V(0, -.021, 0), 1.48, 313, n=97)
    mesh.shape(V(0, 0, 0), [1.474, 1.46, .001], [-.024, 0, 0], 314, n=97)


def fitting_room():
    scene = stage(compile_script("@cast Model human\n@pause 1"))
    shader = Path(__file__).parent/"renderer/shaders/studio.glsl"
    shot = Shot("studio", 0, [(0, (0, 2.11, 6.77), (0, 1.65, 0), 39),
                             (1, (0, 2.11, 6.77), (0, 1.65, 0), 39)])
    return replace(scene, world=studio, shots=[shot], shader=scene.shader+"\n"+shader.read_text("utf-8"))


def pose(mesh, look, yaw=0., mood="happy", t=0., wave=0., jump=0., color=0., turn=0.):
    mesh.uniforms.update(burst=(0., -100., 0.), studioTone=color)
    left = ArmPose(.09+.4*jump, .24+.38*wave, .17+2.23*wave+.035*sin(t*4)+jump)
    right = ArmPose(.17+.61*jump, .32+.055*sin(4*t), .16+.05*cos(t*4)+1.3*jump)
    Human(look).draw(mesh, V(0, 0, 0), yaw=yaw, expression=mood, face_time=t,
                     blink=reaction(t%2.6, 1.12, 1.2, 1.23, 1.32),
                     head_turn=turn, head_bank=.059*sin(t*3.8)-wave*.12,
                     left_arm=left, right_arm=right, jump=jump)


def showcase():
    scene = fitting_room()
    # Time, preset, headline. The first three cuts assemble one actor in place.
    jet = PRESETS["jet"]
    looks = [(0., replace(jet, hair="crop", outfit="tee", gear="none"), "Base"),
             (.8, replace(jet, outfit="tee", gear="none"), "Hair"),
             (1.5, replace(jet, gear="none"), "Jacket"),
             (2.2, jet, "Headphones"),
             (3.8, PRESETS["ivy"], "Ivy"),
             (6.2, PRESETS["sol"], "Sol")]
    shots = []
    for i, (start, end, z1, z2, y1, y2) in enumerate([
            (0., 1.5, 7.82, 5.27, 1.67, 2.25),
            (1.5, 3.8, 6.84, 7.33, 1.68, 1.69),
            (3.8, 6.2, 5.21, 7.66, 2.17, 1.58),
            (6.2, 8.6, 7.63, 6.99, 1.83, 1.81)]):
        shots.append(Shot(f"look-{i}", start, [
            (start, (-.39, y1+.17, z1), (0, y1, 0), 40),
            (end, (.37, y2+.48, z2), (0, y2, 0), 40)]))
    shots.append(Shot("lineup", 8.6, [(8.6, (.6, 1.48, 17.), (0, 1.82, 0), 43),
                                      (11.3, (-.32, 2.83, 16.2), (0, 1.78, 0), 43)],
                      location="rooftop", shadow=((0, 1, 0), 8)))

    def animate(mesh, t):
        if mesh.shot == "lineup":
            dt = t-8.6
            mesh.uniforms.update(burst=(0., -100., 0.))
            for i, look in enumerate(PRESETS.values()):
                phase = dt-i*.14
                u = reaction(phase, .13, .65, 1.54, 2.19)
                wave = ArmPose(.19, .6, .14+u*(2.14+.22*sin(phase*15)))
                jump = jump_height(dt-1., .49, .31) if i==1 else 0.
                Human(look).draw(mesh, V((i-1)*1.99, 0, 0), yaw=(1-i)*.21,
                                 head_turn=(i-1)*.18, head_bank=.11*sin(phase*5.1),
                                 blink=reaction(phase, .05, .13, .16, .24),
                                 expression=expression("happy").blend("surprised", jump*3),
                                 jump=jump, left_arm=wave if i==2 else None,
                                 right_arm=wave if i==0 else None)
            return
        start, look, _ = next(row for row in reversed(looks) if t >= row[0] or not row[0])
        age = t-start
        if t < 3.8:
            yaw = -.44+.86*ease(0., 1.43, t)-.76*ease(1.5, 2.7, t)
            wave = reaction(t, 2.31, 2.7, 3.26, 3.73)*(.97+.11*sin(17*t))
            jump = 0.
        elif t < 6.2:
            yaw = .56-.9*ease(0., 1.47, age)
            wave = 0.
            jump = jump_height(age-1.52, .53, .37)
        else:
            yaw = -.36+2*pi*ease(.03, 1.57, age)+.54*ease(1.57, 2.4, age)
            wave = reaction(age, 1.45, 1.78, 2.03, 2.37)
            jump = 0.
        pose(mesh, look, yaw, "surprised" if jump>.13 else "happy", t, wave, jump,
             float(t>=3.8)+float(t>=6.2), -.16*sin(yaw))
        if 0 <= age < .48:
            for i in range(24):
                angle = i*2.4
                r = .6+age*2.2
                p = V(r*cos(angle), 1.94+1.16*r*sin(angle)+.43*age, .15*sin(i))
                mesh.air.emit(p, .105, sin(pi*age/.48)**2, 4, i/24)

    cues = [(t, "click") for t, _, _ in looks]+[(2.2, "chime"), (3.79, "pass"),
            (5.35, "catch"), (5.85, "step"), (6.22, "click"), (6.98, "pass"),
            (7.76, "spark"), (8.58, "pass"), (8.68, "chime"), (10.09, "step"), (10.43, "spark")]
    return replace(scene, shots=shots, length=11.3, animate=animate, cues=tuple(sorted(cues))), looks
