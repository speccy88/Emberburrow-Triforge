namespace Emberburrow;

public sealed partial class Valbois
{
    // The native sword counter crosses its release threshold at 48. Keep the
    // charge tell and stroke synced to that state, including after quick load.
    private static bool Spinning => Game.Link.State is LinkState.SpinAttacking or LinkState.SpinAttackMotion;
    private static bool HeldBlade => Game.Link.SwordFrames is >= 9 and < 128 && !Spinning;
    private static bool Charged => HeldBlade && Game.Memory.link_spin_attack_step_counter >= 48;
    private int BladePhase => Spinning ? (frame * 2) % 24 : HeldBlade ? 0 : Slash[Math.Clamp(Game.Link.SwordFrames, 0, 8)];
    private float BladeTheta => (SwordAngle[(int)Game.Link.Facing] + BladePhase) * MathF.Tau / 24f;

    private void BladeLight(UiPainter p)
    {
        if (busy || !(HeldBlade || Game.Link.IsSwingingSword)) return;
        float s = p.GameScale;
        int dir = (int)Game.Link.Facing;
        var basePoint = Game.World.PointOn(p, FeetX, FeetY - 10 - Game.Link.Z);
        var hilt = basePoint + new Vector2(DirX[dir] * 10 + (dir == 1 ? 6 : 0), DirY[dir] * 6) * s;
        var color = Shadow ? Violet : Gold;
        var accent = Shadow ? Aqua : Coral;
        static Vector2 radial(float theta) => new(MathF.Sin(theta), -MathF.Cos(theta));
        if (HeldBlade)
        {
            int ticks = Game.Memory.link_spin_attack_step_counter;
            if (ticks == 0) return;
            var tip = hilt + radial(BladeTheta) * 21 * s;
            var foot = basePoint + new Vector2(0, 9 * s);
            // The last bead closes the crescent when the spin is ready.
            for (int j = 0; j <= 12; j++)
            {
                var loc = radial((j - 6) * .211f + MathF.PI) * new Vector2(18, 9);
                var pos = foot + loc * s;
                p.Circle(pos, 1.53f * s, Ink * .81f);
                if (ticks >= 4 * j) p.Circle(pos, 1.06f * s, Charged ? Cream : color);
            }
            float speed = .75f + .24f * MathF.Sin(.33f * frame);
            p.Glow(tip, 17 * s, 17 * s, color * (Charged ? speed : ticks * .008f));
            if (Charged)
            {
                for (int j = 0; j < 4; j++)
                    p.Line(tip, tip + radial(j * MathF.PI * .5f) * s * speed * (j % 2 == 0 ? 6 : 4), 1.08f * s, Cream);
                p.Circle(tip, 1.55f * s, Cream);
            }
            return;
        }
        bool spin = Spinning;
        var origin = spin ? basePoint : hilt;
        float radius = spin ? (S(690) ? 39 : 27) : 22;
        int count = spin ? 23 : Math.Min(9, Game.Link.SwordFrames * 2);
        for (int j = 0; j < count; j++)
        {
            float life = 1 - j / (float)count;
            var a = radial(BladeTheta - j * .125f) * s;
            var b = radial(BladeTheta - (j + 1) * .125f) * s;
            float r = radius - (1 - life) * (spin ? 8 : 3);
            p.Line(origin + a * r, origin + b * (r - .27f), s * (.65f + 3.15f * life), accent * (life * .76f));
            p.Line(origin + a * r, origin + b * (r - .27f), s * (.39f + 1.46f * life), Cream * life);
            if (spin && j % 3 == 0) p.Circle(origin + a * (r + 3 + 1.7f * MathF.Sin(j + frame * .32f)), 1.15f * s * life, color);
            if (spin && S(690))
                p.Line(origin - a * (r - 4), origin - b * (r - 4.27f), s * (.68f + 1.33f * life), color * (.91f * life));
        }
    }
}
