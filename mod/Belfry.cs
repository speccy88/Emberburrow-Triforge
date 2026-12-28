namespace Emberburrow;

public sealed partial class Valbois
{
    // The outer switches describe a single irreversible step in each act.
    // They are distinct from the keeper's health, so dying, retreating or
    // making a regular save while the sigil is open preserves the puzzle.
    private bool Resonating => Abbey && !S(642) && S(652 + BellStage) && !S(655 + BellStage);
    private string Counterspell()
    {
        if (RingHere) return T("D   Brise le cercle d’or", "D   Break the golden ring");
        return BellStage switch
        {
            0 when V(13) < 1 => T("Flèches au sud-ouest", "Arrows to the southwest"),
            0 => T("Arc   ·   Cible ouest", "Bow   ·   West target"),
            1 => T("Bâton   ·   Prisme est", "Staff   ·   East prism"),
            _ => T("Givre   ·   Brasier central", "Frost   ·   Central brazier")
        };
    }
    private bool InWard(Fighter f) => f.Elite && Resonating && RingHere;
    private void BeginPeal(Sprite s, Fighter f)
    {
        f.RingAge = 1;
        f.RingX = s.X + 8; f.RingY = s.Y + 14;
        // The opening is a quarter turn from the hero at the start of the tell.
        // It stays fixed even if the player dashes behind the casting monster.
        f.Gap = (int)MathF.Round(MathF.Atan2(FeetY - f.RingY, FeetX - f.RingX) * 24 / MathF.PI)
            + (f.Phase % 2 == 0 ? 12 : -12);
        f.Touched = false;
        Play(Abbey ? "glas" : "spell", Abbey ? .41f : .29f);
        Log($"Peal {Site} · {f.RingX},{f.RingY} · gap {f.Gap} · frame {frame}");
    }
    private static float RingRadius(int age) => Math.Max(0, age - 34) * 1.67f + 8;
    private static bool SafeSector(Fighter f, float angle) => MathF.Cos(angle - f.Gap * MathF.PI / 24) > .765f;
    private void RingStep(Fighter f)
    {
        if (f.RingAge == 0) return;
        if (++f.RingAge > 113) { f.RingAge = 0; return; }
        if (f.RingAge <= 34 || f.Touched) return;
        int dx = FeetX - f.RingX, dy = FeetY - f.RingY;
        if (Math.Abs(MathF.Sqrt(dx * dx + dy * dy) - RingRadius(f.RingAge)) > 6) return;
        f.Touched = true;
        if (SafeSector(f, MathF.Atan2(dy, dx)) || Game.Link.Blinking > 0 || recovery > 0 ||
            !Sight(f.RingX, f.RingY, FeetX, FeetY)) return;
        if (!StarGuard()) Game.Link.Damage(Math.Max(3, (Abbey ? 10 : 8) - Game.Items[Equipment.Armor].Level - Power(1)));
        recovery = 48;
        Log($"Wave touched {Site} · frame {frame}");
    }
    private void PaintPeal(Paint g, Fighter f)
    {
        int age = f.RingAge;
        if (age < 1) return;
        var p = g.P;
        var center = Game.World.PointOn(p, f.RingX, f.RingY);
        float scale = p.GameScale;
        bool charging = age <= 34;
        float radius = charging ? 46 - age * .88f : RingRadius(age);
        float opacity = charging ? .68f + .27f * MathF.Sin(.29f * age) : Math.Min(1, (114 - age) * .08f);
        for (int i = 0; i < 72; i++)
        {
            float theta = i * MathF.Tau / 72;
            bool safe = SafeSector(f, theta);
            if (safe && !charging && i % 3 != 0) continue;
            var ray = new Vector2(MathF.Cos(theta), MathF.Sin(theta));
            var tip = center + ray * (radius * scale);
            Color color = (safe ? Aqua : Coral) * opacity;
            if (charging || !safe)
                p.Line(tip, tip - ray * ((charging ? 3f : 6f) * scale), scale * (safe ? .9f : 1.4f), color * .72f);
            p.Circle(tip, scale * (safe ? .82f : 1.36f), color);
            if (i % 4 == 0 && !safe) p.Circle(tip, scale * .72f, Cream * opacity);
        }
        if (charging)
        {
            float angle = f.Gap * MathF.PI / 24;
            var target = center + new Vector2(MathF.Cos(angle), MathF.Sin(angle)) * scale * 48;
            g.Hint(T("Abri", "Safe"), target.X / g.S, target.Y / g.S - 10, Aqua, 86, true);
        }
    }
    private void RingShield(Paint g, Fighter f, int x, int y)
    {
        var p = g.P;
        float scale = p.GameScale;
        var center = Game.World.PointOn(p, x, y - 21);
        p.Glow(center, 34 * scale, 34 * scale, Gold * .33f);
        for (int i = 0; i < 48; i++)
        {
            float turn = i * MathF.Tau / 48 + f.Tick * .024f;
            var tip = center + new Vector2(MathF.Cos(turn), MathF.Sin(turn)) * scale * 31;
            p.Circle(tip, (i % 8 == 0 ? 2.4f : .95f) * scale, i % 8 == 0 ? Cream : Gold);
        }
        g.Head(T("D   Traverse !", "D   Cross!"), center.X / g.S, (center.Y - 44 * scale) / g.S, Gold, 208, 1.03f, true);
    }
    // Buckler bearers commit to a direction until the end of their lunge.
    private static bool Buckler(Fighter f) => f.Kind is 18 or 23 or 28 && f.Rest <= 0 && f.Stun <= 0 && f.Rush <= 0 && (f.FaceX != 0 || f.FaceY != 0);
    private bool FacingGuard(Sprite s, Fighter f)
    {
        if (!Buckler(f)) return false;
        var dir = Aim(f.FaceX, f.FaceY);
        var attacker = Aim(Game.Link.X - s.X, Game.Link.Y - s.Y);
        return Vector2.Dot(dir, attacker) > .48f;
    }
    private void PaintBuckler(Paint g, Fighter f, int x, int y)
    {
        var p = g.P;
        var center = Game.World.PointOn(p, x, y - 6);
        float bearing = MathF.Atan2(f.FaceY, f.FaceX);
        for (int i = -8; i <= 8; i++)
        {
            float theta = bearing + i * .126f;
            var pt = center + new Vector2(MathF.Cos(theta), MathF.Sin(theta) * .81f) * p.GameScale * 24;
            p.Circle(pt, p.GameScale * (i % 4 == 0 ? 1.72f : 1.05f), Aqua);
        }
    }
}
