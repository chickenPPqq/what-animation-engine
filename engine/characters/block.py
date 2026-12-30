"""A small configurable robot for procedural block animation."""

from dataclasses import dataclass
from math import asin, atan2, cos, hypot, pi, sin

from engine.animation.acting import Hand, expression as resolve_face
from engine.animation.block_gait import foot_offsets
from engine.core import V, roll, rot, tilt


@dataclass(frozen=True)
class BlockActor:
    shell: int = 101
    trim: int = 102
    visor: int = 103
    lights: int = 104
    stride: float = .64
    clearance: float = .15

    def __post_init__(self):
        if not 0 < self.stride <= 1.2 or not 0 <= self.clearance <= .45:
            raise ValueError("Use stride in (0, 1.2] and clearance in [0, .45].")

    def draw(self, mesh, origin, distance, *, expression="happy", blink=False,
             head_turn=0., head_bank=0., wave=0., movement=1., run=0., jump=0.,
             head_pitch=0., gaze=(0., 0.), left_arm=None, right_arm=None):
        """Draw the actor and return hand attachments keyed by local X side.

        The actor faces +Z. Its left arm (+1) appears on the viewer's right.
        An explicit ArmPose overrides the swing and wave for that arm only.
        """
        if not (0 <= movement <= 1 and 0 <= run <= 1 and jump >= 0):
            raise ValueError("Expected movement and run in [0, 1] and nonnegative jump.")
        origin = origin + V(0, jump, 0)
        mood = resolve_face(expression)
        gx, gy = gaze
        if not (0 <= blink <= 1 and -1 <= gx <= 1 and -1 <= gy <= 1):
            raise ValueError("Expected blink in [0, 1] and gaze components in [-1, 1].")
        phase = pi * distance / self.stride
        swing = movement * cos(phase)
        chest = origin + V(.037 * swing, 1.49 + (.043 + .07*run) * movement * sin(phase)**2, 0)
        twist = rot(.12 * swing) @ roll(.041 * swing) @ tilt(.26*run*movement)

        def body(offset, size, material):
            mesh.box(chest + twist @ V(*offset), size, material, R=twist)

        body((0, 0, 0), (.94, .88, .61), self.shell)
        body((0, -.39, 0), (.98, .11, .64), self.visor)
        body((0, .09, .32), (.53, .23, .05), self.visor)
        for i in range(3):
            body((-.15 + .15*i, .09, .35), (.11, .13, .025), self.lights)

        hands = {}
        for side, pose in ((-1, right_arm), (1, left_arm)):
            z, lift = foot_offsets(distance, self.stride, self.clearance, side)
            z *= movement
            lift *= movement*(1+run)
            leg = tilt(-asin(z))
            # Raise the ankle by the depth of the rotated sole below its center.
            ankle = origin + V(side*.241, lift + .23*abs(z), z)
            mesh.box(ankle + leg @ V(0, .63, 0), (.43, .82, .44), self.visor, R=leg)
            mesh.box(ankle + leg @ V(0, .115, 0), (.45, .23, .46), self.trim, R=leg)
            shoulder = chest + twist @ V(side*.65, .29, 0)
            if pose is not None:
                upper, elbow, hand = pose.solve(shoulder, twist, side)
                hands[side] = hand
                mesh.box(shoulder + upper @ V(0, -.115, 0), (.31, .51, .32), self.shell, R=upper)
                mesh.ball(elbow, .164, self.visor)
                mesh.box(hand.point(y=.20), (.29, .28, .30), self.shell, R=hand.rotation)
                mesh.box(hand.center, (.40, .23, .32), self.trim, R=hand.rotation)
                continue
            lift_arm = wave if side == 1 else 0.
            arm = twist @ roll(side*(.12 + 2.22*lift_arm)) @ tilt(-side*(.37+.62*run)*swing)
            mesh.box(shoulder + arm @ V(0, -.27, 0), (.315, .76, .42), self.shell, R=arm)
            hands[side] = Hand(shoulder + arm @ V(0, -.72, 0), arm)
            mesh.box(hands[side].center, (.30, .22, .39), self.trim, R=arm)

        body((0, .47, 0), (.26, .27, .26), self.visor)
        head = rot(head_turn) @ roll(head_bank) @ tilt(-head_pitch)
        center = chest + V(0, .995, 0)

        def face(x, y, z, size, material, angle=0.):
            mesh.box(center + head @ V(x, y, z), size, material, R=head @ roll(angle))

        face(0, 0, 0, (1.19, .94, .93), self.shell)
        face(0, 0, .481, (1.05, .73, .065), self.visor)
        face(0, .588, 0, (.052, .25, .052), self.visor)
        mesh.ball(center + head @ V(0, .74, 0), .102, self.trim)
        for side in (-1, 1):
            face(side*.626, 0, 0, (.11, .36, .35), self.trim)
            x = side*.22 + .104*gx
            if abs(mood.brow) > .001:
                face(x, .25 + .028*gy, .521, (.20, .095*abs(mood.brow), .025),
                     self.lights, side*mood.brow)
            height = mood.eye_height*(1-blink) + .03*blink
            face(x, .075 + .062*gy, .521, (.094, height, .025), self.lights, side*mood.squint)
            if abs(mood.corners) > .001:
                dx = .44*abs(mood.corners)
                face(side*(mood.mouth_width+dx)/2, -.181+mood.corners/2, .521,
                     (hypot(dx, mood.corners), .04, .025), self.lights,
                     side*atan2(mood.corners, dx))
        face(0, -.181, .521, (mood.mouth_width, mood.mouth_height, .025), self.lights)
        return hands
