"""Editable stage layouts. Coordinates use X across the set and +Z toward camera."""
from dataclasses import dataclass
from math import cos, isfinite, pi, sin
from random import Random

from ..core import V, roll, rot

THEMES = ("classroom", "home", "street")
LIGHTS = ("day", "sunset", "night")
ITEMS = ("desk", "plant", "sofa", "shelf", "lamp", "bench", "cone", "cart")
WOOD, WALL, FLOOR, LIT, GLASS, ROAD, PAINT, FABRIC, METAL = range(401, 410)
TEAL, GOLD, CREAM, DARK, RED = 0x17888A, 0xFFAC32, 0xFFF1CC, 0x22243B, 0xEE4958


@dataclass(frozen=True)
class Item:
    kind: str
    x: float
    z: float
    angle: int = 0

    def __post_init__(self):
        if self.kind not in ITEMS or self.angle not in (0, 90, 180, 270):
            raise ValueError("Choose a valid prop and a rotation of 0, 90, 180 or 270")
        if not all(isfinite(n) for n in (self.x, self.z)) or not (-5 <= self.x <= 5 and -5 <= self.z <= 3):
            raise ValueError("Prop center must be inside X -5..5 and Z -5..3")


@dataclass(frozen=True)
class Layout:
    theme: str
    light: str
    items: tuple = ()

    def __post_init__(self):
        if self.theme not in THEMES or self.light not in LIGHTS:
            raise ValueError("Use classroom, home or street and day, sunset or night")
        if len(self.items) > 64:
            raise ValueError("Use at most 64 props per set")

    def lines(self, name):
        rows = [f"@set {name} {self.theme} {self.light} empty"]
        for p in self.items:
            rows.append(f"@place {name} {p.kind} {p.x} {p.z} {p.angle}")
        return "\n".join(rows)

    def draw(self, mesh):
        if self.theme == "street":
            street(mesh)
        else:
            interior(mesh, self.theme)
        for item in self.items:
            furniture(mesh, item)


DEFAULTS = {
    "classroom": Layout("classroom", "day", tuple(
        Item("desk", s*x, z) for s in (-1, 1) for x in (1.95, 3.65) for z in (-3.7, -1.22, 1.26)
    )+(Item("plant", -4.86, -4.65), Item("shelf", 4.71, -4.78))),
    "home": Layout("home", "sunset", (
        Item("sofa", -.38, -3.52), Item("shelf", 3.07, -4.66), Item("plant", -2.73, -3.8),
        Item("lamp", 1.86, -3.55), Item("plant", 3.08, -.26), Item("bench", -3.3, -.86))),
    "street": Layout("street", "night", (
        Item("cart", -2.36, -3.16), Item("bench", 2.61, -2.9), Item("cone", 2.41, .33),
        Item("cone", 2.96, 1.5), Item("plant", 4.42, -3.1))),
}


def furniture(mesh, item):
    origin = V(item.x, 0, item.z)
    R = rot(item.angle*pi/180)

    def box(x, y, z, size, color, k=PAINT, bank=0.):
        mesh.box(origin+R@V(x,y,z), size, k, color, R=R@roll(bank))

    def ball(x, y, z, size, color, k=PAINT, bank=0.):
        mesh.ball(origin+R@V(x,y,z), size, k, color, R=R@roll(bank), n=11, m=8)

    if item.kind == "desk":
        box(0, 1.17, 0, (1.45,.11,.89), 0xD78A52, WOOD)
        box(0, .99, 0, (1.27,.26,.7), 0x935438, WOOD)
        for s in (-1,1):
            for j in (-1,1):
                box(.57*s,.54,.29*j,(.064,1.08,.064),DARK,METAL)
                box(.42*s,.345,.83+.25*j,(.06,.69,.06),TEAL,METAL)
            box(.42*s,1.06,1.11,(.052,.85,.065),TEAL,METAL)
        box(0,.71,.86,(1,.1,.65),0xBC7143,WOOD)
        box(0,1.34,1.12,(1,.36,.1),0xE49B54,WOOD)
        box(-.24,1.26,.04,(.63,.07,.44),TEAL)
        box(-.24,1.31,.04,(.59,.034,.405),CREAM)
        box(.27,1.25,.1,(.34,.035,.036),GOLD)
    elif item.kind == "plant":
        mesh.shape(origin,[.3,.42,.46,.46,.001],[0,.53,.54,.68,.68],PAINT,0xC56843,R=R)
        for i in range(14):
            a = i*2.4
            ball(.34*cos(a),1.18+.28*sin(i),.34*sin(a),(.16,.66,.126),
                 (0x387B51,0x75B857,0x216958)[i%3],PAINT,-.79*cos(a))
    elif item.kind == "lamp":
        ball(0,.064,0,(.38,.073,.38),DARK)
        box(0,1.35,0,(.053,2.66,.053),GOLD,METAL)
        mesh.shape(origin,[.54,.36,.001],[2.26,3.05,3.05],LIT,0xFFBE65,R=R)
        ball(0,2.24,0,.14,CREAM,LIT)
    elif item.kind == "sofa":
        box(0,.44,0,(3.48,.62,1.29),0x135367,FABRIC)
        box(0,1.11,-.53,(3.37,1.33,.36),TEAL,FABRIC)
        for s in (-1,1):
            box(s*1.66,.76,0,(.31,.86,1.41),TEAL,FABRIC)
            box(s*.75,.79,.12,(1.48,.25,1.08),0x3EA1A3,FABRIC)
            box(s*1.08,1.25,-.09,(.69,.68,.26),GOLD if s<0 else RED,FABRIC,-s*.21)
            for j in (-1,1):
                box(s*1.46,.135,j*.47,(.16,.27,.16),DARK)
    elif item.kind == "shelf":
        for s in (-1,1):
            box(.84*s,1.66,0,(.11,3.32,.72),0x844735,WOOD)
        for j in range(5):
            box(0,.1+j*.79,0,(1.75,.1,.72),0xAD6743,WOOD)
            if j<4:
                for i in range(8):
                    h = .44+.19*abs(sin(j*7+i))
                    box(-.68+i*.19,.15+j*.79+h/2,.03,(.166,h,.51),
                        (TEAL,RED,CREAM,GOLD,DARK)[(i+3*j)%5])
                    box(-.68+i*.19,.3+j*.79,.29,(.145,.03,.014),CREAM)
    elif item.kind == "bench":
        for s in (-1,1):
            box(.95*s,.38,0,(.103,.76,.68),DARK,METAL)
            box(.95*s,1.1,-.32,(.075,1,.075),DARK,METAL)
        for j in range(3):
            box(0,.79,.255*(j-1),(2.62,.1,.23),0xCA7342,WOOD)
            box(0,1.08+.22*j,-.25,(2.62,.18,.097),0xBE6231,WOOD)
    elif item.kind == "cone":
        box(0,.06,0,(.61,.12,.61),DARK)
        mesh.shape(origin,[.27,.06,.001],[.1,.91,.91],PAINT,0xF45423,R=R)
        mesh.shape(origin,[.194,.155],[.41,.56],PAINT,CREAM,R=R)
    elif item.kind == "cart":
        box(0,1,0,(2.34,1.22,1.04),RED)
        box(0,1.61,0,(2.54,.12,1.21),CREAM)
        for s in (-1,1):
            box(1.05*s,2.43,-.31,(.067,1.65,.067),DARK,METAL)
            ball(s*.81,.37,.54,(.38,.38,.102),DARK)
            ball(s*.81,.37,.62,(.19,.19,.051),GOLD)
        for i in range(9):
            box((i-4)*.306,3.21,0,(.306,.32,1.55),RED if i%2 else CREAM)
            ball((i-4)*.306,3.06,.71,(.153,.16,.078),RED if i%2 else CREAM)
        for j in range(5):
            ball((j-2)*.41,1.81,0,(.185,.21,.19),GOLD if j%2 else RED)
            box((j-2)*.41,2.02,0,(.06,.13,.06),TEAL)
        box(0,1.09,.54,(1.47,.44,.04),GOLD,LIT)
        for j in range(3):
            box((j-1)*.37,1.09,.58,(.19,.19,.04),RED,PAINT,.785)


def interior(mesh, theme):
    school = theme == "classroom"
    def block(x,y,z,size,color,kind=PAINT):
        mesh.box(V(x,y,z),size,kind,color)

    block(0,-.08,0,(13,.16,24),0xD7BA93 if school else 0xAF623C,FLOOR if school else WOOD)
    block(0,3.8,-5.83,(13,7.6,.18),0xF2DCB1 if school else 0xDF9661,WALL)
    block(0,.64,-5.68,(13,1.28,.1),TEAL if school else 0x8E493A,WOOD)
    block(0,1.31,-5.61,(13,.083,.08),CREAM)
    block(0,7.1,0,(13,.18,18),CREAM,WALL)
    for s in (-1,1):
        block(6.09*s,3.55,0,(.16,7.1,18),CREAM,WALL)
        x = s*4.47
        block(x,3.46,-5.61,(2.75,3.79,.12),DARK)
        block(x,3.46,-5.53,(2.56,3.6,.072),0x7CCFE9,GLASS)
        block(x,3.46,-5.45,(.074,3.68,.11),CREAM)
        block(x,3.49,-5.45,(2.65,.074,.11),CREAM)
        block(x,1.56,-5.44,(2.94,.14,.41),CREAM)
        if school:
            for z in (-3.,1.,5.):
                block(s*2.25,6.63,z,(2.95,.11,.37),CREAM,LIT)
    if school:
        block(0,3.46,-5.53,(5.84,2.83,.17),0xA66D44,WOOD)
        block(0,3.46,-5.41,(5.64,2.62,.084),0x13574E,WALL)
        block(0,2.1,-5.27,(6,.11,.38),0x9B643C,WOOD)
        block(1.5,2.22,-5.19,(.43,.14,.21),GOLD)
        for a,b in [((-2.32,2.74),(-2.32,4.13)),((-2.32,2.74),(-.82,2.74)),
                    ((-2.32,4.13),(-.82,2.74)),((-2.3,3),(-2.08,3)),((-2.08,3),(-2.08,2.74))]:
            mesh.rod(V(*a,-5.35),V(*b,-5.35),.022,PAINT,CREAM)
        for j in range(4):
            for i in range(4):
                block(.32+i*.59,4.19-.36*j,-5.346,(.31+.22*abs(sin(j+i)),.045,.021),
                      CREAM if j else GOLD)
        for r, z, color in [(.51,-5.57,DARK),(.45,-5.49,CREAM)]:
            mesh.ball(V(0,5.61,z),(r,r,.087),PAINT,color)
        for j in range(12):
            a = j*pi/6
            block(.38*cos(a),5.61+.38*sin(a),-5.398,(.045,.045,.03),DARK)
        for x,y in [(.135,-.233),(0,.33)]:
            mesh.rod(V(0,5.61,-5.37),V(x,5.61+y,-5.37),.024,PAINT,DARK)
    else:
        block(0,.01,-1.21,(5.39,.02,3.45),0xB53250,FABRIC)
        block(0,.026,-1.21,(5.17,.013,3.23),0xEEA360,FABRIC)
        block(0,.04,-1.21,(5.02,.017,3.08),0xAC304E,FABRIC)
        for j in range(-1,2):
            x = j*1.66
            block(x,3.81,-5.55,(1.48,2.11,.18),DARK)
            block(x,3.81,-5.43,(1.32,1.95,.08),CREAM)
            block(x,3.81,-5.36,(1.13,1.73,.04),(TEAL,RED,0x543785)[j+1])
            mesh.ball(V(x,4.06,-5.32),(.38,.38,.034),PAINT,GOLD)
            mesh.box(V(x,3.47,-5.28),(.72,.72,.04),PAINT,0x19384C,R=roll(.785))
            mesh.ball(V(x,5.32+.23*j*j,-5.31),.078,LIT,GOLD)
        for j in range(-8,9):
            x = j*.33
            p = V(x,5.34+.094*x*x,-5.27)
            mesh.ball(p,.061,LIT,0xFFB352)
            if j>-8:
                mesh.rod(last,p,.012,PAINT,DARK)
            last = p


def street(mesh):
    rng = Random(38)
    mesh.box(V(0,-.1,0),(70,.2,35),ROAD,DARK)
    mesh.box(V(0,6,-29),(100,50,.2),GLASS,0x6253AB)
    for j in range(-10,11):
        x = j*2.33
        h = rng.uniform(6,18)
        mesh.box(V(x,h/2,-17-rng.random()*4),(2.24,h,3),111,rng.random())
    for s in (-1,1):
        for j in range(5):
            x = s*(3.72+4.84*j)
            color = (0xEF6542,0x12B6BD,0xA352AE)[(j+s)%3]
            mesh.box(V(x,4.1,-7.52),(4.72,8.2,4.27),WALL,0x403551)
            mesh.box(V(x,2.02,-5.29),(4.31,3.72,.11),GLASS,color)
            for i in range(-2,3):
                mesh.box(V(x+i,2.02,-5.16),(.065,3.81,.12),METAL,DARK)
                mesh.box(V(x+i,5.97,-5.25),(.71,1.04,.13),LIT if i%2 else PAINT,
                         GOLD if i%2 else DARK)
            mesh.box(V(x,4.36,-5.2),(4.61,.94,.29),PAINT,color)
            for i in range(-3,4):
                mesh.box(V(x+.51*i,4.36,-5.03),(.22,.34+.13*cos(i),.07),LIT,CREAM,R=roll(.23))
            mesh.box(V(x,3.79,-4.89),(4.63,.09,1.14),LIT,color)
        for j in range(2):
            x = s*(1.69+2.53*j)
            mesh.rod(V(x,0,-4.52),V(x,4.88,-4.52),.063,METAL,DARK)
            mesh.ball(V(x,4.91,-4.52),(.21,.26,.21),LIT,GOLD)
    for j in range(-12,13):
        x = j*.37
        p = V(x,5.71+.062*x*x,-4.25)
        if j>-12:
            mesh.rod(last,p,.019,METAL,DARK)
        mesh.ball(p-V(0,.107,0),(.098,.142,.098),LIT,(GOLD,RED,CREAM)[j%3])
        last = p
