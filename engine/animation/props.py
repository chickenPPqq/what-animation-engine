"""Reusable garden furniture and a parcel with explicit grip points."""
from math import cos, pi, sin

from ..core import V, ease, roll, tilt
from .motion import jump_height
from .performance import body_at


def stool(mesh, base, height):
    mesh.box(base+V(0, height-.065, 0), (1.16, .13, .67), 204)
    mesh.box(base+V(0, height-.019, 0), (1.173, .037, .68), 303, 0xE7983D)
    for s in (-1, 1):
        for j in (-1, 1):
            mesh.box(base+V(s*.43, height*.5-.05, j*.236), (.096, height-.1, .096), 204)


def present(mesh, p, age):
    mesh.box(p-V(0, .06, 0), (.661, .365, .484), 303, 0xFA244D)
    mesh.box(p-V(0, .06, 0), (.112, .376, .493), 305, 0xFFBD29)
    mesh.box(p-V(0, .06, 0), (.665, .376, .092), 305, 0xFFBD29)
    R = tilt(-2.51*ease(.15, .72, age))
    lid = p+V(0, .12, -.25)+R@V(0, .06, .25)
    mesh.box(lid, (.697, .122, .512), 303, 0xFF4952, R=R)
    mesh.box(lid, (.112, .132, .528), 305, 0xFFBD29, R=R)
    mesh.box(lid, (.711, .132, .092), 305, 0xFFBD29, R=R)
    for s in (-1, 1):
        mesh.ball(lid+R@V(.114*s, .138, 0), (.156, .069, .093), 305, 0xFFB216,
                  R=R@roll(.41*s))
    mesh.ball(lid+R@V(0, .119, .027), .093, 305, 0xFFE677)
    if age <= .44:
        return
    rise = ease(.44, .96, age)
    cake = p+V(0, .115, 0)
    mesh.shape(cake, [.001,.26,.26,.001], [0,0,.28*rise,.28*rise], 303, 0xFF86B6)
    mesh.shape(cake, [.27,.27,.001], [.225*rise,.31*rise,.31*rise], 305, 0xFFF6D4)
    for j in range(10):
        a = j*pi/5
        mesh.ball(cake+V(.24*cos(a), .28*rise, .24*sin(a)), .058*rise, 305, 0xFFF6D4)
    tip = cake+V(0, .59*rise, 0)
    mesh.rod(cake+V(0, .31*rise, 0), tip, .038, 305, 0x2BDBFF)
    if rise>.9:
        mesh.ball(tip+V(0,.088,0), (.057,.103+.012*sin(age*32),.06), 112)
        mesh.air.emit(tip, .27, .82, 4, .73)
    dt = age-.79
    if 0 < dt < 1.44:
        for j in range(78):
            a = j*2.4
            pos = tip+V(1.85*cos(a), 2.35+2.25*(j%9)/8-4.27*dt, .78*sin(a))*dt
            if pos[1] > 0:
                mesh.box(pos, (.051,.112,.016), 305, (0xFF2759,0x00E3DE,0xFFCE21)[j%3],
                         R=roll(a+dt*9)@tilt(j+dt*11))


class Props:
    def __init__(self, plan, positions):
        self.plan = plan
        self.positions = positions
        self.seats = []
        self.transfers = [b for b in plan.beats if b.action == "give"]
        self.pickup = next((b for b in plan.beats if b.action == "pickup"), None)
        self.opening = next((b.start for b in plan.beats if b.action == "open"), float("inf"))
        for b in plan.beats:
            if b.action not in ("sit", "pickup", "give"):
                continue
            name = b.target
            look = plan.cast[name].look
            x = positions[name]
            z = body_at(plan.beats, name, b.start, look.height).z
            if b.action == "sit":
                length = (look.shoulder[1]-.89)/2
                self.seats.append((plan.location_at(b.frame), V(x, 0, z-length-.14), length+.10))
            if b.action == "pickup":
                toward = positions[self.transfers[0].recipient] if self.transfers else 0.
                self.side = 1 if toward >= x else -1
                self.table = V(x+self.side*1.078, look.shoulder[1]-.045, z+.34)
            if b.action == "give":
                other = plan.cast[b.recipient].look
                if abs(z-body_at(plan.beats, b.recipient, b.start, other.height).z) > .001:
                    raise ValueError("Finish both performers' travel before the handoff")

    def draw(self, mesh, t, bodies, beat):
        for location, pos, height in self.seats:
            if mesh.location == location:
                stool(mesh, pos, height)
        if not self.pickup:
            return {}
        pick = self.pickup
        # The narrow display stand leaves room for the hand under the box.
        if mesh.location == self.plan.location_at(pick.frame):
            anchor = self.table+V(self.side*.228, -.247, 0)
            mesh.box(anchor*V(1, .5, 1), (.163, anchor[1], .233), 204)
            mesh.box(anchor+V(0, -.047, 0), (.227, .094, .51), 303, 0x177C83)
            mesh.box(anchor*V(1, 0, 1)+V(0, .04, 0), (.382, .08, .45), 204)
        holder, side = pick.target, self.side

        def carry(name, hand):
            body = bodies[name]
            shoulder = self.plan.cast[name].look.shoulder[1]
            hop = 0.
            if beat and not body.seat:
                if beat.action == "jump" and beat.target == name:
                    hop = jump_height(t-beat.start, .49, .38)
                if beat.action == "surprised" and beat.speaker == name:
                    hop = jump_height(t-beat.start, .36, .13)
            return V(self.positions[name]+.764*hand, shoulder+.087+body.bob+hop,
                     body.z+.57+.13*body.run)-V(0, 1, 1)*body.seat*(shoulder-.89)/2

        def grip(center, hand):
            return center-V(.156*hand, .39, 0)

        reach = {}
        age = t-pick.start
        lift = ease(.45, 1.12, age)
        center = self.table*(1-lift)+carry(holder, side)*lift
        center[1] += .185*sin(lift*pi)
        weight = ease(.04, .45, age)
        for event in self.transfers:
            if t < event.start:
                break
            other = event.recipient
            u = (t-event.start)/(event.end-event.start)
            if u < 1:
                mid = V((self.positions[holder]+self.positions[other])/2, 2.057, bodies[holder].z+.509)
                a, b = ease(.03, .48, u), ease(.56, .98, u)
                center = carry(holder, side)*(1-a)+mid*(a-b)+carry(other, -side)*b
                reach[holder] = side, grip(center if u<.56 else mid, side), 1-ease(.56, .93, u)
                reach[other] = -side, grip(mid if u<.48 else center, -side), ease(.08, .48, u)
                break
            holder, side = other, -side
            center = carry(holder, side)
        if not reach and weight:
            reach[holder] = side, grip(center, side), weight
        present(mesh, center, t-self.opening)
        return reach
