"""Original block figures. All dimensions are in screenplay stage units."""
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from math import cos, pi, sin
import re

import numpy as np

from ..animation.acting import ArmPose, expression as face_pose
from ..animation.performance import bone, joint
from ..core import V, roll, rot, tilt, unit

CHOICES = {
    "build": ("slim", "regular", "broad"),
    "hair": ("crop", "sweep", "puffs", "bob", "shaved"),
    "outfit": ("tee", "jacket", "overalls", "hoodie"),
    "gear": ("none", "phones", "glasses", "cap"),
}
COLORS = ("skin", "dye", "top", "pants", "accent")
SKIN, HAIR, FABRIC, DETAIL, SHINE = range(301, 306)
INK, WHITE, GOLD = 0x21182C, 0xFFF7E7, 0xFFBA38


@dataclass(frozen=True)
class Look:
    build: str = "regular"
    height: float = 1.
    hair: str = "sweep"
    outfit: str = "jacket"
    gear: str = "phones"
    skin: str = "ed995d"
    dye: str = "44233a"
    top: str = "ff991b"
    pants: str = "222449"
    accent: str = "00e3d3"

    def __post_init__(self):
        if not .90 <= self.height <= 1.10:
            raise ValueError("Height must be between 0.90 and 1.10")
        for key, values in CHOICES.items():
            if getattr(self, key) not in values:
                raise ValueError(f"Choose {key} from {', '.join(values)}")
        for key in COLORS:
            if not re.fullmatch("[0-9a-fA-F]{6}", getattr(self, key)):
                raise ValueError(f"Use six hex digits for {key}")

    def declaration(self, name):
        options = " ".join(f"{k}={v}" for k, v in asdict(self).items())
        return f"@cast {name} human {options}"

    @property
    def width(self):
        return {"slim": .78, "regular": .89, "broad": 1.02}[self.build]

    @property
    def shoulder(self):
        return V(self.width/2+.18, 1.78+2.3*(self.height-1), 0.)


PRESETS = {
    "jet": Look(),
    "ivy": Look("slim", .94, "puffs", "overalls", "glasses",
                "ae5841", "301a3a", "ff678b", "007f83", "ffcd49"),
    "sol": Look("broad", 1.06, "crop", "hoodie", "cap",
                "ffbd8d", "783b2b", "8950ec", "292245", "d5ff54"),
}


def parse_look(parts):
    preset = parts[0] if parts and "=" not in parts[0] else None
    if preset and preset not in PRESETS:
        raise ValueError(f"Unknown human preset {preset!r}")
    options = {}
    for part in parts[1:] if preset else parts:
        key, sep, value = part.partition("=")
        if not sep or key not in Look.__dataclass_fields__ or key in options:
            raise ValueError(f"Invalid or duplicate character option {part!r}")
        options[key] = float(value) if key == "height" else value
    return replace(PRESETS[preset or "jet"], **options)


@lru_cache(128)
def bevel(size, radius):
    """Flat panels with curved edges, including the top and bottom faces."""
    half = np.asarray(size)*.5
    r = min(radius, min(half)*.92)
    faces = []
    for axis in range(3):
        a, b = (axis+1)%3, (axis+2)%3
        def cuts(h):
            return [-h, -h+r, h-r, h]
        for sign in (-1, 1):
            v = np.empty((4, 4, 3))
            v[:, :, axis] = sign*half[axis]
            v[:, :, a] = np.array(cuts(half[a]))*sign
            v[:, :, b] = np.array(cuts(half[b]))[:, None]
            core = np.clip(v, -half+r, half-r)
            n = unit(v-core)
            faces.append((core+r*n, n))
    return faces


@dataclass(frozen=True)
class Human:
    look: Look

    def draw(self, mesh, origin, distance=0., *, expression="happy", blink=0.,
             head_turn=0., head_bank=0., head_pitch=0., gaze=(0., 0.),
             left_arm=None, right_arm=None, jump=0., movement=0., yaw=0., body_pose=None, actor="",
             face_time=0.):
        style = self.look
        skin, dye, top, pants, accent = (int(getattr(style, k), 16) for k in COLORS)
        root = origin+V(0, jump, 0)
        frame = rot(yaw)
        w = style.width
        shift = style.shoulder[1]-1.78
        waist = 1.05+shift
        floor = root.copy()
        if body_pose:
            length = (waist-.16)/2
            root = root+V(0, body_pose.bob-length*body_pose.seat, -length*body_pose.seat)
            frame = frame@tilt(body_pose.lean)
        hip = root+V(0, waist, 0)
        chest = hip+frame@V(0, .44, 0)

        def parts(base, axes):
            def part(x, y, z, size, color, mat=FABRIC, *, angle=0., edge=0., ball=False):
                p = base+axes@V(x, y, z)
                R = axes@roll(angle) if angle else axes
                if ball:
                    mesh.ball(p, size, mat, color, R=R, n=14, m=10)
                elif edge:
                    for q, n in bevel(size, edge):
                        mesh.add(q@R.T+p, mat, color, n=n@R.T, uv=q)
                else:
                    mesh.box(p, size, mat, color, R=R)
            return part

        body = parts(chest, frame)
        jacket, bib, hood = (style.outfit == k for k in ("jacket", "overalls", "hoodie"))
        body(0, 0, 0, (w, .91, .56), top, edge=.07)
        body(0, .47, 0, (.32, .26, .34), skin, SKIN)
        body(0, -.402, 0, (w+.016, .095, .564), pants if bib else top, edge=.023)
        if hood:
            body(0, .34, -.23, (w+.12, .48, .54), top, edge=.17)
            body(0, -.2, .285, (.59, .24, .06), top, edge=.04)
            body(0, -.09, .312, (.46, .026, .025), accent)
        if jacket:
            body(0, .014, .285, (.34, .844, .037), WHITE)
            body(0, .113, .308, (.159, .159, .018), accent, angle=.785)
            body(0, .113, .321, (.076, .076, .014), pants, angle=.785)
            body(0, .01, -.287, (.34, .34, .022), WHITE, angle=.785)
            body(0, .01, -.305, (.215, .215, .022), accent, angle=.785)
        if bib:
            body(0, -.218, .28, (w+.012, .466, .07), pants)
            body(0, .093, .283, (.57, .327, .067), pants)
            body(0, .053, .322, (.32, .203, .033), top, edge=.035)
        if style.outfit == "tee":
            body(0, .096, .295, (.34, .34, .024), accent, angle=.785)
            body(0, .096, .312, (.2, .2, .017), top, angle=.785)
        hands = {}
        for s, arm in ((-1, right_arm), (1, left_arm)):
            if jacket:
                body(s*.19, 0, .304, (.036, .84, .026), pants)
                body(s*.29, -.207, .295, (.166, .04, .02), pants, angle=s*.53)
                body(s*.225, .33, .3, (.13, .24, .063), top, angle=-s*.55)
            if bib or hood:
                body(s*.191, .306, .308, (.112 if bib else .029, .3, .034),
                     pants if bib else WHITE, angle=-s*.12)
                body(s*.17, .176, .333, (.041, .042, .017), GOLD, SHINE, ball=True)
            lateral = frame@V(s*w*.253, 0, 0)
            if body_pose:
                foot = body_pose.feet[int(s>0)]
                sole = floor+lateral+rot(yaw)@V(0, foot.lift, foot.forward)
                leg = parts(sole, rot(yaw))
                ankle = sole+V(0, .16, 0)
                thigh = hip+lateral
                knee = joint(thigh, ankle, length, length, rot(yaw)@V(0, 0, 1))
                for a, b in ((thigh, knee), (knee, ankle)):
                    segment = parts((a+b)*.5, bone(a, b))
                    segment(0, 0, 0, (w*.474, float(np.linalg.norm(a-b))+.068, .429),
                            pants, edge=.051)
                mesh.ball(knee, (w*.227, .208, .209), FABRIC, pants)
                mesh.soles.append((sole+rot(yaw)@V(0, 0, -.17), sole+rot(yaw)@V(0, 0, .30)))
                if foot.lift == 0 and not jump:
                    mesh.contacts.append((actor, s, foot.plant, sole+rot(yaw)@V(0, 0, -.26),
                                          sole+rot(yaw)@V(0, 0, .39)))
            else:
                leg = parts(root+lateral, frame)
                leg(0, (waist+.29)/2, 0, (w*.474, waist-.15, .45), pants, edge=.042)
            leg(0, .32, 0, (w*.49, .097, .46), pants, edge=.018)
            leg(0, .165, .065, (w*.49, .214, .632), top, edge=.055)
            leg(0, .051, .065, (w*.50, .102, .65), WHITE, edge=.039)
            leg(0, .158, .335, (w*.48, .157, .108), WHITE, edge=.04)
            for k in range(2):
                leg(0, .27, .12+.083*k, (.213, .02, .032), accent)
            shoulder = hip+frame@V(s*style.shoulder[0], .73, 0)
            upper, elbow, hand = (arm or ArmPose(.08, .21)).solve(shoulder, frame, s)
            hands[s] = hand
            sleeve = parts(shoulder, upper)
            forearm = parts(hand.center, hand.rotation)
            sleeve(0, -.115, 0, (.322, .513, .417), top, edge=.055)
            sleeve(0, -.276, 0, (.33, .058, .426), accent, edge=.015)
            mesh.ball(elbow, .15, FABRIC if hood or jacket else SKIN, top if hood or jacket else skin)
            forearm(0, .244, 0, (.292, .31, .354), top if hood or jacket else skin,
                    FABRIC if hood or jacket else SKIN, edge=.053)
            forearm(0, .14, 0, (.309, .083, .367), pants if jacket else accent, edge=.016)
            forearm(0, 0, 0, (.292, .259, .336), skin, SKIN, edge=.081)
            forearm(-s*.136, -.008, .089, (.067, .092, .084), skin, SKIN, ball=True)

        mood = face_pose(expression)
        tremor = mood.tremble*sin(31*face_time)
        head = frame@rot(head_turn)@roll(head_bank+mood.bank+.015*tremor)@tilt(-head_pitch)
        face = parts(chest+frame@V(0, .998, 0), head)
        face(0, 0, 0, (1.14, 1.034, .974), skin, SKIN, edge=.205)
        gx, gy = gaze
        gx = max(-1., min(1., gx+mood.glance))
        for s in (-1, 1):
            face(s*.562, -.073, 0, (.101, .138, .103), skin, SKIN, ball=True)
            x = s*.212+.047*gx
            y = -.026+.048*gy
            closed = max(blink, mood.wink if s == 1 else 0.)
            h = mood.eye_height*.55*(1-closed)+.013*closed
            face(x, y, .49, (.057+.021*closed, h, .027), INK, DETAIL, angle=s*mood.squint, ball=True)
            if h > .05:
                face(x-.014, y+h*.38, .515, (.018, .021, .009), WHITE, SHINE, ball=True)
            face(s*.222, .145+.025*gy+mood.brow_lift+s*mood.asymmetry, .491,
                 (.163, .036, .024), dye, DETAIL, angle=s*(mood.brow-.08)+3*mood.asymmetry, edge=.011)
            face(s*.299, -.143, .488, (.069+.056*mood.blush, .027+.033*mood.blush, .008),
                 0xE67565, DETAIL, ball=True)
            if mood.blush > .02:
                for j in (-1,0,1):
                    face(s*.30+j*.042, -.144, .498, (.008,.031*mood.blush,.005),
                         0xDB3C50, DETAIL, angle=-.38, ball=True)
            if mood.tears > .01:
                length = mood.tears*(.26+.065*sin(10*face_time+s))
                r = mood.tears
                face(x, y-.031-length/2, .505, (.038*r,length*.58,.023*r), 0x32B9F5, SHINE, ball=True)
                face(x, y-.031-length, .505, (.044*r,.057*r,.033*r), 0x32B9F5, SHINE, ball=True)
                face(x-.012*r, y-.03-length, .505+.03*r, (.012*r,.016*r,.006*r), WHITE, SHINE, ball=True)
            if style.gear == "glasses":
                face(s*.49, -.005, .53, (.206, .037, .034), INK, DETAIL)
                face(s*.585, -.005, .23, (.029, .048, .62), INK, DETAIL)
                face(s*.588, -.006, .516, (.024, .028, .028), GOLD, SHINE, ball=True)
                for j in range(20):
                    a = j*pi/10
                    face(s*.218+.18*cos(a), -.021+.18*sin(a), .546,
                         (.031, .066, .034), INK, DETAIL, angle=a)
        if style.gear == "glasses":
            face(0, .013, .545, (.099, .031, .03), INK, DETAIL)
        if mood.sweat > .01:
            phase = (.4+face_time*.93) % 1.
            drop = .153-.27*phase**2
            r = max(.0001, mood.sweat*sin(pi*phase)**.5)
            face(.404, drop, .501, (.044*r,.081*r,.032*r), 0x36C5FF, SHINE, ball=True)
            face(.391, drop+.014*r, .501+.031*r, (.012*r,.024*r,.006*r), WHITE, SHINE, ball=True)
        for j in range(-10, 11):
            u = j/10
            x = u*mood.mouth_width*.56
            y = -.234+mood.corners*u*u+mood.smirk*u+.009*tremor*cos(6*u)
            half = .5*mood.mouth_height*(1-.56*u*u)
            face(x, y, .493, (.019, half, .014), INK, DETAIL, ball=True)
            if mood.grin > .02 and abs(j) < 9:
                face(x, y+half*.54, .507, (.017, .018*mood.grin, .008), WHITE, DETAIL, ball=True)
                if abs(j) < 6:
                    face(x, y-half*.56, .507, (.017,.021*mood.grin,.008), 0xF34567, DETAIL, ball=True)
        if style.hair != "shaved":
            face(0, .42, -.029, (1.234, .42, 1.065), dye, HAIR, edge=.173)
            face(0, .09, -.384, (1.156, .794, .397), dye, HAIR, edge=.136)
            for s in (-1, 1):
                face(s*.551, .192, .02, (.13, .469, .704), dye, HAIR, edge=.059)
                if style.hair == "bob":
                    face(s*.547, -.08, -.123, (.225, 1.06, .727), dye, HAIR, edge=.11)
                if style.hair == "puffs":
                    for i in range(7):
                        a = i*2.4
                        face(s*(.55+.133*cos(a)), .54+.14*sin(a), -.161+.079*sin(2*a),
                             (.235, .233, .246), dye, HAIR, ball=True)
                    face(s*.47, .426, .116, (.141, .114, .122), accent, ball=True)
            for i in range(5):
                sweep = style.hair == "sweep"
                face((i-2)*.201, .414+.037*sin(4*i), .437,
                     (.257, .401 if sweep else .277, .221), dye, HAIR,
                     angle=-.63 if sweep else .09*sin(i), edge=.088)
        if style.gear == "phones":
            face(0, .635, 0, (1.236, .098, .215), INK, edge=.046)
            for s in (-1, 1):
                face(s*.635, .303, 0, (.089, .685, .203), INK, edge=.04)
                face(s*.645, -.039, 0, (.203, .425, .437), INK, edge=.084)
                face(s*.71, -.039, 0, (.156, .351, .37), accent, edge=.075)
                face(s*.794, -.039, 0, (.018, .104, .104), WHITE, SHINE, ball=True)
        if style.gear == "cap":
            face(0, .548, -.01, (1.304, .425, 1.153), top, edge=.185)
            face(0, .37, .554, (1.286, .082, .629), accent, edge=.04)
            face(0, .565, .571, (.155, .155, .026), WHITE, angle=.785)
            face(0, .772, 0, (.077, .046, .077), accent, ball=True)
        return hands
