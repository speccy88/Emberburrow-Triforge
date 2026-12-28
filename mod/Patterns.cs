namespace Emberburrow;
public sealed partial class Valbois
{
    // Wind-ups adapt the original mine's rushes, marked ground, guards and area attacks.
    // Targets lock at the beginning of a move. A dodge remains valid while the keeper turns.
    private enum MoveKind { Rush, Fan, Mark, Shock }
    private static bool MayGuard(Fighter f) => f.Kind is 6 or 10 or 12 or 14 or 21 or 22 or 31 or 34;
    private MoveKind NextMove(Fighter f, int distance)
    {
        int turn = f.Phase + 1;
        if (f.Kind == 27 && turn % 2 == 1) return MoveKind.Mark;
        if (f.Kind == 28) return turn % 3 == 0 ? MoveKind.Shock : MoveKind.Rush;
        if (f.Elite && distance <= 48 && turn % (f.Kind is 16 or 22 or 25 ? 2 : 3) == 0) return MoveKind.Shock;
        if (turn % 2 == 0 && f.Kind is 9 or 13 or 15 or 19 or 20 or 21 or 24 or 25 or 27 or 29 or 30 or 31) return MoveKind.Mark;
        return f.Archer || f.Kind == 25 || f.Elite && turn % 3 == 0 ? MoveKind.Fan : MoveKind.Rush;
    }
    private bool Sight(int x, int y, int tx, int ty)
    {
        int n = Range(tx - x, ty - y) / 5;
        for (int i = 1; i < n; i++)
            if (!FloorAt(x + (tx - x) * i / n, y + (ty - y) * i / n)) return false;
        return true;
    }
    private static int Radius(Fighter f) => f.Action == MoveKind.Shock ? 45 : f.Elite ? 24 : 18;
    private void CallForHelp(Sprite s, Fighter f)
    {
        if (S(WaveFlag)) return;
        int kind = f.Kind switch { 26 => 32, 27 => 33, 28 => 34, 29 => 14, 30 => 34, 31 => 33, 16 => 2, 17 => 3, 18 => 5, 19 => 8, 20 => 9, 21 => 10, 22 => 11, 23 => 7, 24 => 4, _ => 13 };
        // All positions are evaluated in the live map. An occupied landing is never a spawn.
        ReadOnlySpan<(int, int)> points = [(-45, 0), (45, 0), (-32, -25), (32, -25), (0, 46), (0, -39)];
        foreach (var (dx, dy) in points)
        {
            int x = s.X + dx, y = s.Y + dy;
            if (!CanMove(x + 8, y + 14, 7) || Range(x - Game.Link.X, y - Game.Link.Y) < 33 ||
                foes.Any(o => o.IsAlive && Range(x - o.X, y - o.Y) < 24) ||
                area.Objects.Any(o => Range((x + 8) / 16 - o.X, (y + 14) / 16 - o.Y) < 2)) continue;
            var a = creature.Spawn(x, y);
            if (a == null) return;
            var helper = a.Data<Fighter>();
            helper.Stage = Site; helper.Index = 93; helper.Kind = kind;
            helper.Max = helper.Hp = Math.Max(2, f.Max / 9);
            helper.Wait = 44; helper.Alerted = true; helper.Style = 2;
            foes.Add(a);
            SetFlag(WaveFlag);
            FloatText(a, T("Renfort", "Reinforcement"), Aqua, 58);
            Log($"Reinforcement {floor} · {kind} · {x},{y}");
            Play("lever", .23f);
            return;
        }
    }

    private void Impact(Sprite s, Fighter f)
    {
        int x = s.X, y = s.Y, r = Radius(f);
        bool ring = f.Action == MoveKind.Shock;
        if (!ring) { x += f.X; y += f.Y; }
        int dx = x - Game.Link.X, dy = y - Game.Link.Y;
        if (dx * dx + dy * dy <= r * r && Game.Link.Blinking == 0 && recovery == 0 &&
            Sight(s.X + 8, s.Y + 14, FeetX, FeetY))
        {
            if (!StarGuard()) Game.Link.Damage(Math.Max(2, (ring ? 8 : f.Elite ? 6 : 4) - Game.Items[Equipment.Armor].Level - Power(1)));
            recovery = 50;
        }
        Pulse(x + 8, y + 14, r, ring ? Coral : Violet);
        Play(ring ? "barrel" : "spell", .36f);
        f.Rest = ring ? 48 : 34;
        f.Wait = f.Elite ? 20 : 40;
    }
    private void Warn(Paint g, Fighter f, int x, int y)
    {
        var p = g.P;
        float scale = p.GameScale;
        var feet = Game.World.PointOn(p, x, y);
        if (f.Guard > 0)
        {
            p.Glow(feet - new Vector2(0, 12 * scale), 27 * scale, 23 * scale, Aqua * .35f);
            for (int n = 0; n < 20; n++)
            {
                float theta = n * MathF.PI / 10;
                p.Circle(feet + new Vector2(MathF.Cos(theta) * f.Reach, MathF.Sin(theta) * 9) * scale, 1.15f * scale, Aqua);
            }
        }
        if (f.Telegraph <= 0) return;
        var aim = Aim(f.X, f.Y);
        bool marked = f.Action == MoveKind.Mark, shock = f.Action == MoveKind.Shock;
        var center = marked ? Game.World.PointOn(p, x + f.X, y + f.Y) : feet;
        float r = (marked || shock ? Radius(f) : f.Elite ? 19 : 13) * scale;
        Color col = marked ? Violet : shock ? Gold : Coral;
        p.Glow(center, r, r, col * (.28f + .13f * MathF.Sin(.32f * frame)));
        if (!marked && !shock)
        {
            p.Line(center, center + aim * r * 2.4f, 3 * g.S, col * .95f);
            if (f.Action == MoveKind.Fan && f.Elite)
            {
                var perpendicular = new Vector2(-aim.Y, aim.X);
                foreach (int sign in new[] { -1, 1 }) p.Line(center, center + (aim * 1.95f + perpendicular * sign * .93f) * r, 2 * g.S, col * .68f);
            }
        }
        float squish = marked || shock ? 1 : .46f;
        for (int i = 0; i < 28; i++)
        {
            float theta = MathF.Tau / 28 * i;
            var unit = new Vector2(MathF.Cos(theta), squish * MathF.Sin(theta));
            p.Circle(center + unit * r, scale * .93f, col);
            if (marked || shock) p.Circle(center + unit * r * (1 - f.Telegraph / 34f), scale * .51f, Cream * .75f);
        }
        string alert = shock ? T("Recule !", "Fall back!") : marked ? T("Esquive !", "Dodge!") : "!";
        float top = feet.Y / g.S - (f.Elite ? 59 : 41) * scale / g.S;
        g.Head(alert, feet.X / g.S, top, col, 152, 1.08f, true);
    }
    private sealed class Effect
    {
        public int X, Y, Time, Max, Radius;
        public Color Tint;
        public string Title;
    }
    private readonly List<Effect> effects = new(24);
    private void Pulse(int x, int y, int radius, Color color) =>
        effects.Add(new Effect { X = x, Y = y, Time = 14, Max = 14, Radius = radius, Tint = color });
    private void FloatText(Sprite s, string value, Color color, int time = 37) =>
        effects.Add(new Effect { X = s.X + 8, Y = s.Y - (s == guardian ? 33 : 18), Time = time, Max = time, Tint = color, Title = value });
    private void Effects(Paint g)
    {
        var p = g.P;
        foreach (var a in effects)
        {
            float k = 1 - (float)a.Time / a.Max;
            var center = Game.World.PointOn(p, a.X, a.Y);
            var color = a.Tint * Math.Min(1, (1 - k) * 4);
            if (a.Title != null)
            {
                g.Label(a.Title, center.X / g.S, center.Y / g.S - 38 * k, color, max: 175, center: true);
                continue;
            }
            for (int i = 0; i < 18; i++)
            {
                float theta = MathF.Tau / 18 * i;
                p.Circle(center + new Vector2(MathF.Cos(theta), MathF.Sin(theta)) * a.Radius * p.GameScale * (.21f + k * .83f), p.GameScale * (1.75f - k), color);
            }
        }
    }
}
