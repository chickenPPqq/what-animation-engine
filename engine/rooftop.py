"""Block a cast, cameras and timed actions on the bundled screenplay sets."""
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path
from runpy import run_path

from .animation.acting import ArmPose, expression
from .animation.emotions import emotion_at
from .animation.motion import jump_height, reaction
from .animation.performance import Reach, body_at
from .animation.props import Props
from .camera import Move, Shot, shoulder
from .characters.human import Human
from .core import V, ease
from .effects.sparks import SparkBurst
from .physics import Ballistic, spring_response
from .locations import garden, pier
from .environments.layout import LIGHTS
from .screenplay import FPS, SHELLS


def cameras(plan, positions, star_x):
    views = {
        "establish": [((-2.63, 4.14, 12.88), (0, 2.06, -1.31), 44),
                      ((1.68, 2.16, 10.83), (0, 1.99, -.74), 43)],
        "wide": [((1.7, 1.35, 6.84), (.19, 1.91, 0), 39),
                 ((.25, 1.51, 6.72), (.16, 1.83, 0), 39)],
        "portrait": [((-.18, 2.5, 5.93), (.19, 2.48, 0), 37),
                     ((.61, 2.35, 5.76), (.19, 2.48, 0), 37)],
        "sky": [((.82, 2.52, 6.63), (.14, 2.57, 0), 42),
                ((-.46, 2.41, 7.69), (0, 2.72, 0), 42)],
    }
    count = len(positions)
    distance = (6.75, 7.65, 11.85, 16.25)[count]
    views["group"] = [((.78, 1.47, distance+.4), (0, 1.99, 0), 43),
                      ((-.43, 1.88, distance), (0, 2., 0), 43)]
    if count > 1:
        views["wide"] = views["group"]
        views["portrait"] = [((.31, 2.43, distance-1.1), (0, 2.43, 0), 41),
                             ((-.32, 2.56, distance-1.46), (0, 2.48, 0), 41)]
        views["sky"] = [((.72, 2.05, distance-.12), (0, 2.6, 0), 43),
                        ((-.51, 2.88, distance+.86), (0, 2.64, 0), 43)]
    for name, x in positions.items():
        aim = x+max(-.18, min(.18, star_x-x))
        views[name] = [((x*.76-.26, 2.3, 5.64), (aim, 2.48, 0), 39),
                       ((x*.76+.12, 2.47, 5.13), (aim, 2.53, 0), 39)]
    def head(name, t):
        look = plan.cast[name].look
        if not look:
            return (positions[name], 2.48, 0.)
        pose = body_at(plan.beats, name, t, look.height)
        return (positions[name], 2.49+2.3*(look.height-1)-.45*pose.seat, pose.z-.45*pose.seat)

    shots = []
    for i, (frame, kind) in enumerate(plan.cuts):
        end = plan.cuts[i+1][0] if i+1 < len(plan.cuts) else plan.frames
        location = plan.location_at(frame)
        if kind.startswith("shoulder-"):
            _, near, far = kind.split("-")
            side = 1 if positions[near] < positions[far] else -1
            a = b = shoulder(head(near, frame/FPS), head(far, frame/FPS), side)
        elif kind in views:
            a, b = views[kind]
        else:  # The star can be in free flight or held at chest height.
            a = ((star_x-.2, 2.53, 5.42), (star_x, 2.85, .6), 39)
            b = ((star_x+.2, 2.65, 4.99), (star_x, 2.85, .6), 39)
        if end-frame < 24:
            b = a
        keys = [(frame/FPS, *a), (end/FPS, *b)]
        if kind == "portrait" and len(positions) == 2 and any(
                b.action in ("give", "open") and b.frame == frame for b in plan.beats):
            keys = [(frame/FPS, (-.36, 2.07, 9.91), (0, 2.12, 0), 41),
                    (end/FPS, (.31, 2.44, 9.54), (0, 2.13, 0), 41)]
        if kind in positions and plan.cast[kind].look and any(
                beat.target == kind and beat.action in ("walk", "run", "sit", "stand", "pickup")
                for beat in plan.beats):
            keys = []
            moving = next((beat.action for beat in plan.beats if beat.action in ("walk", "run")
                           and beat.target == kind and frame <= beat.frame < end), None)
            x = positions[kind]
            sitting = any(b.action == "sit" and b.target == kind and b.frame == frame
                          for b in plan.beats)
            for f in [*range(frame, end, 4), end]:
                u = (f-frame)/(end-frame)
                body = body_at(plan.beats, kind, f/FPS, plan.cast[kind].look.height)
                z = body.z
                if moving == "walk":
                    eye = (x-1.90+.65*u, 1.32+.44*u, z+6.18)
                    aim = (x+.24, 1.68, z)
                elif sitting:
                    eye = (x-2.67+1.32*u, 1.93-.26*body.seat, z+5.22)
                    aim = (x, 1.69-.22*body.seat, z-.28*body.seat)
                elif moving:
                    eye = (x-1.05+.72*u, 1.08+.67*u, z+6.63)
                    aim = (x+.12, 1.68, z)
                else:
                    eye = (x+.65-.86*u, 2.21-.29*body.seat, z+6.82-.37*u)
                    aim = (x-.44*x, 2.03-.42*body.seat, z)
                keys.append((f/FPS, eye, aim, 42))
        moves = []
        for f, effect, value, duration in plan.lens:
            if frame <= f < end:
                if effect == "whip":
                    value = head(value, min(f/FPS+duration, end/FPS))
                moves.append(Move(effect, f/FPS, duration, value))
        shots.append(Shot(f"{kind}-{i+1}", frame/FPS, keys, shadow=((0, 1, 0), 8),
                          moves=tuple(moves), aperture=2.2 if kind.startswith("shoulder-") else 1.,
                          location=location, light="dusk" if location == "pier" else "noon"))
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
    actors = {name: Human(role.look) if role.kind == "human" else
              replace(kit["robot"], shell=SHELLS[role.color])
              for name, role in plan.cast.items() if role.kind != "star"}
    star_name = next((name for name, role in plan.cast.items() if role.kind == "star"), None)
    positions = {name: 1.99*(i-(len(actors)-1)/2) for i, name in enumerate(actors)}
    animated = {b.target for b in plan.beats if b.action in ("walk", "run", "sit", "stand",
                                                             "pickup", "give")}
    animated.update(b.recipient for b in plan.beats if b.recipient)
    props = Props(plan, positions)
    catch = next((b for b in plan.beats if b.action == "catch"), None)
    contact = catch.start+.7 if catch else None
    receiver = catch.target if catch else next(iter(actors), None)
    x = positions.get(receiver, 0.)
    side = -1 if x > 0 else 1
    mark = kit["mark"].copy()
    if isinstance(actors.get(receiver), Human):
        mark += actors[receiver].look.shoulder-V(.65, 1.78, 0)
    mark[0] = x+side*mark[0] if actors else 0.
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
        layout = plan.layouts.get(mesh.location)
        mesh.uniforms["setTime"] = float(LIGHTS.index(layout.light)) if layout else 0.
        mesh.uniforms["indoor"] = float(layout is not None and layout.theme != "street")
        age = t-contact if contact is not None else -100.
        grip = ease(-.67, -.06, age)
        present = ease(.32, 1.3, age)
        wink = weight = dt = 0.
        wishing = -1.
        beat = next((b for b in plan.beats if b.start <= t < b.end), None)
        if beat:
            dt = t-beat.start
            u = dt/(beat.end-beat.start)
            weight = reaction(u, 0., .16, .77, 1.)
            if beat.action == "wink" and beat.speaker == star_name:
                wink = reaction(u, .14, .21, .32, .4)
            elif beat.action == "wish":
                wishing = dt

        look_up = ease(.35, 1.42, wishing)
        recoil = spring_response(age, drop.impact_speed*1.83, frequency=2.34, damping=.52)
        lift = .12+.89*grip-recoil+.42*present
        holding = ArmPose(lift, .12+(pi/2-lift-.12)*grip, .13*(1-grip), .10*present)
        focused = ease(-.5, .02, age)
        bodies = {name: body_at(plan.beats, name, t, plan.cast[name].look.height)
                  for name in animated}
        reach = props.draw(mesh, t, bodies, beat)
        for i, (name, actor) in enumerate(actors.items()):
            px = positions[name]
            phase = t+.49*i
            mood = expression("happy" if age > 0 else "neutral")
            surprise = jump = 0.
            wave = (.98 if len(actors) > 1 else .61)*reaction(wishing, 1., 1.6, 2.18, 2.7)
            if beat and beat.speaker == name:
                mood = mood.blend(beat.action, weight)
                if beat.action == "surprised":
                    surprise = weight
                    jump = jump_height(dt, .36, .13)
            elif beat and beat.target == name:
                if beat.action == "jump":
                    jump = jump_height(dt, .49, .38)
                elif beat.action == "wave":
                    wave = weight*(1.+.12*sin(19*dt))
            inward = -1 if px > 0 else 1
            free = ArmPose(.12+.24*surprise+.48*jump, .18+.52*surprise,
                           .16+.72*surprise+2.13*wave+.055*sin(4*phase)+jump)
            inner = holding if name == receiver else ArmPose(.16+.07*sin(4*phase), .22, .12)
            blink = max(reaction(phase%2.7, .72, .79, .82, .9),
                        reaction(wishing, 0., .11, .45, .55))
            gaze = inward*(.63-.49*present) if star_name else 0.
            pitch = .19-.43*focused+.17*present+.37*look_up if star_name else 0.
            if beat and beat.speaker in positions and len(actors) > 1:
                gaze += weight*(max(-.88, min(.88, positions[beat.speaker]-px))-gaze)
                pitch *= 1.-weight
            options = {}
            z = 0.
            arms = {inward: inner, -inward: free}
            if name in bodies:
                body = bodies[name]
                options.update(body_pose=body, actor=name)
                z = body.z
                arms = {s: body.arm(s) for s in (-1, 1)}
                if name == receiver and grip:
                    arms[side] = holding
                if wave or surprise:
                    arms[-inward] = free
                if name in reach:
                    hand, point, amount = reach[name]
                    arms[hand] = Reach(arms[hand], point, amount)
                    if beat and beat.action == "wave":
                        arms[-hand] = free
                if beat and beat.action == "give" and name in (beat.target, beat.recipient):
                    other = beat.recipient if name == beat.target else beat.target
                    gaze = (.93 if positions[other] > px else -.93)*weight
                    pitch = -.18*weight
                    mood = mood.blend("happy", weight)
                if beat and beat.action == "pickup" and name == beat.target:
                    gaze, pitch = props.side*.77*weight, -.28*weight
                if beat and beat.action == "open":
                    gaze, pitch = inward*.76*weight, (-.29+.22*ease(.45, 1., dt))*weight
                    mood = mood.blend("surprised", reaction(dt, .65, .87, 1.08, 1.39))
                if body.seat:
                    jump = 0.
                if not (beat and beat.speaker == name):
                    mood = mood.blend("happy", .82 if name in reach else .38)
            mood = emotion_at(plan.emotions.get(name, ()), t, mood)
            if isinstance(actor, Human):
                options["face_time"] = t
            if beat and beat.speaker == name and name in plan.dialogue.tracks:
                mood = mood.speaking(plan.dialogue.opening(name, t))
            hands = actor.draw(mesh, V(px, 0, z), 0, movement=0, jump=jump,
                               expression=mood,
                               gaze=(gaze, .64-1.22*focused+.36*present+.31*look_up if star_name else 0.),
                               head_pitch=pitch, head_turn=.41*gaze, head_bank=.075*sin(3*phase)-.12*surprise,
                               left_arm=arms[1], right_arm=arms[-1], blink=blink, **options)
            if name == receiver:
                palm = hands[side].point(z=.16+.32*cos(pi/5))
        if not star_name:
            mesh.uniforms.update(burst=(0., -100., 0.))
            return
        if age >= 0:
            star = palm
            sparks.emit(mesh.air, age)
        elif age >= -drop.hit_time:
            star = drop.at(age+drop.hit_time)
        else:
            height = 3.46 if len(actors) > 1 else 3.13
            hover = V(mark[0]-.04*side+.087*sin(4*t), height+.102*cos(5*t), .62)
            snap = ease(-.87, -drop.hit_time, age)
            star = hover*(1-snap)+V(*drop.origin)*snap
        kit["star"](mesh, star, .14*sin(t*5)*(1-grip), t, plan.dialogue.opening(star_name, t), wink=wink)
        mesh.uniforms.update(burst=tuple(star))
        for frame in plan.flashes:
            elapsed = t-frame/FPS
            if -.23 <= elapsed < .48:
                mesh.uniforms["flash"] = .34*reaction(elapsed, -.23, -.035, .01, .24)
                radius = .24+3.7*ease(-.18, .48, elapsed)
                for j in range(44):
                    angle = j*2.4+elapsed
                    offset = V(cos(angle), sin(angle), .21*sin(j))*radius
                    mesh.air.emit(star+offset, .14, sin(pi*(elapsed+.23)/.71)**2, 4, j/44)
        for i in range(12):
            angle = i*2.4+t*.86
            p = star + V(.43*cos(angle), .39*sin(angle), .13*sin(i))
            mesh.air.emit(p, .091, sin(t*3+i)**2, 4, i/12)
        constellation(mesh, star, wishing)

    base = kit["cinematic"]

    def rooftop(mesh):
        base.world(mesh)
        # The group camera can see below the front lip of the original stage.
        mesh.box(V(0, -2.2, 0), (17, 4, 5.87), 113)

    locations = {"rooftop": rooftop, "garden": garden, "pier": pier}
    locations.update({key: layout.draw for key, layout in plan.layouts.items()})
    surfaces = dict(base.lighting.surfaces)
    for shell in SHELLS.values():
        surfaces[shell] = surfaces[101]
    surfaces[203] = surfaces[213] = surfaces[105]
    folder = Path(__file__).parent/"renderer/shaders"
    shader = "\n".join((folder/name).read_text("utf-8") for name in ("sets.glsl", "locations.glsl"))
    return replace(base, length=plan.frames/FPS, shots=cameras(plan, positions, mark[0]),
                   locations=locations, shader=base.shader+"\n"+shader,
                   lighting=replace(base.lighting, surfaces=surfaces),
                   animate=animate, cues=tuple(sorted(cues)))
