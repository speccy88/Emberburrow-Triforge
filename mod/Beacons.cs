namespace Emberburrow;
public sealed partial class Valbois
{

    private readonly List<(bool dark, int x, int y, int tx, int ty)> rays = new();
    private int beamCode = -1;
    private int LensCode => (S(740) ? 1 : 0) + (S(741) ? 2 : 0) + (S(742) ? 4 : 0) + (S(743) ? 8 : 0);
    private static bool SlashLens(Mark o) => S(o.Flag) == (o.Index < 2);
    private void TraceBeam()
    {
        beamCode = LensCode;
        rays.Clear();
        var light = book.Areas[In(27, false)];
        var start = light.Objects.FirstOrDefault(o => o.Kind == "focus" && o.Index == 0);
        if (start == null) return;
        int x = start.X, y = start.Y, dx = 1, dy = 0, ox = x, oy = y;
        bool night = false;
        int wells = 0;
        var visited = new HashSet<(bool, int, int, int, int)>();
        bool found = false;
        while (visited.Add((night, x, y, dx, dy)))
        {
            var map = book.Areas[In(27, night)];
            x += dx; y += dy;
            if (map.Free(x, y)) continue;
            var hit = map.Objects.FirstOrDefault(o => o.X == x && o.Y == y);
            if (hit == null) { x -= dx; y -= dy; }
            rays.Add((night, ox, oy, x, y));
            ox = x; oy = y;
            if (hit?.Kind == "lens")
            {
                (dx, dy) = SlashLens(hit) ? (-dy, -dx) : (dy, dx);
                continue;
            }
            if (hit?.Kind == "raygate")
            {
                var other = book.Areas[In(27, !night)].Objects.FirstOrDefault(o => o.Kind == "raygate" && o.Index == hit.Index);
                if (other == null) break;
                wells |= 1 << hit.Index;
                ox = x = other.X; oy = y = other.Y;
                night = !night;
                continue;
            }
            found = hit?.Kind == "focus" && hit.Index == 1 && !night && wells == 3;
            break;
        }
        Log($"Ray {Site} · {beamCode} · {rays.Count} segments · {wells} · {found} · frame {frame}");
        if (found && !S(732))
        {
            SetFlag(732); Play("cristal", .51f);
            Alert(T("Le fanal éclaire les deux rives.", "Both shores glow in the beacon’s light."), 182);
            SyncDecks();
        }
    }
    private void WorkshopLight(UiPainter p)
    {
        float s = p.GameScale;
        float glint = .51f + .18f * MathF.Sin(frame * .057f);
        if (floor == 25)
        {
            var goal = Game.World.PointOn(p, 26 * 16 + 8, 12 * 16 + 8);
            p.Glow(goal, 22 * s, 22 * s, Gold * glint);
            if (S(730)) return;
            var cart = Game.World.PointOn(p, CartX * 16 + 8, CartY * 16 + 9);
            for (int v = 0; v < 4; v++)
            {
                int ix = V(211) + DirX[v], iy = V(212) - DirY[v];
                if (ix < 0 || ix > 4 || iy < 0 || iy > 4 || book.Rail[4 - iy][ix] != '1') continue;
                var dir = new Vector2(DirX[v], DirY[v]);
                bool lit = Shadow == (v < 2);
                var tint = (v < 2 ? Aqua : Gold) * (lit ? .98f : .35f);
                var pt = cart + dir * (22 + glint * 5) * s;
                var side = new Vector2(-dir.Y, dir.X);
                for (int sign = -1; sign <= 1; sign += 2)
                    p.Line(pt, pt + (side * sign * 3 - dir * 4) * s, 1.84f * s, tint);
            }
        }
        if (floor == 27)
        {
            foreach (var r in rays)
            {
                if (r.dark != Shadow) continue;
                Vector2 a = Game.World.PointOn(p, r.x * 16 + 8, r.y * 16 + 3), b = Game.World.PointOn(p, r.tx * 16 + 8, r.ty * 16 + 3);
                var tint = S(732) ? Aqua : Shadow ? Violet : Gold;
                p.Line(a, b, 5.5f * s, tint * .31f);
                p.Line(a, b, 2.65f * s, tint);
                p.Line(a, b, .93f * s, Cream);
                p.Glow(b, 21 * s, 21 * s, tint * glint);
                for (int j = 0; j < 3; j++) p.Circle(Vector2.Lerp(a, b, (frame + j * 25) % 75 / 75f), 1.87f * s, Cream);
            }
            foreach (var o in area.Objects.Where(o => o.Kind == "lens"))
            {
                var pt = Game.World.PointOn(p, o.X * 16 + 8, o.Y * 16 + 3);
                var d = new Vector2(1, SlashLens(o) ? -1 : 1) * 7.55f * s;
                var normal = new Vector2(-d.Y, d.X);
                var glass = Shadow ? Violet : Aqua;
                bool lit = rays.Any(r => r.dark == Shadow && r.tx == o.X && r.ty == o.Y);
                p.Circle(pt + new Vector2(0, 1.5f * s), s * 12.9f, Dark * .77f);
                p.Circle(pt, s * 12.2f, Bronze);
                p.Circle(pt - new Vector2(0, .61f * s), s * 11.25f, lit ? Gold : Trim);
                p.Circle(pt, s * 10.2f, Ink);
                p.Circle(pt, s * 9.1f, glass * (lit ? .44f : .25f));
                p.Line(pt - d, pt + d, 5.67f * s, Dark);
                p.Line(pt - d, pt + d, 4.12f * s, glass);
                p.Line(pt - d + normal * .088f, pt + d + normal * .088f, 1.51f * s, Cream);
                for (int k = -1; k <= 1; k += 2)
                {
                    p.Circle(pt + normal * k * .87f, 1.15f * s, Bronze);
                    p.Circle(pt + normal * k * .87f, .67f * s, Gold);
                    p.Circle(pt + d * k, 2.61f * s, Dark);
                    p.Circle(pt + d * k, 1.98f * s, Gold);
                    p.Circle(pt + d * k - new Vector2(0, .58f * s), 1.02f * s, Cream);
                }
                if (lit) p.Glow(pt, 19 * s, 19 * s, glass * (glint * .43f));
            }
        }
        foreach (var o in area.Objects)
        {
            var pt = Game.World.PointOn(p, o.X * 16 + 8, o.Y * 16 - 1);
            if (o.Kind == "waterkey" && !S(o.Flag) || o.Kind == "wheel" && V(214) != o.Index && !S(731) ||
               o.Kind == "signal" && Running && o.Index == V(217) || o.Kind == "clock" && !Running && !S(733) ||
               o.Kind == "line" && S(733) || o.Kind == "raygate" || o.Kind == "offering" && S(Seal(floor)) && !S(o.Flag))
                p.Glow(pt, 25 * s, 24 * s, (Shadow ? Aqua : Gold) * (glint * .72f));
            if (o.Kind == "stop" || o.Kind == "signal")
            {
                var g = new Paint(p, root);
                float x = pt.X / g.S, y = (pt.Y - 23 * s) / g.S;
                int n = o.Index + (o.Kind == "signal" ? 1 : 0);
                bool active = o.Kind == "signal" ? SignalLit(o.Index) : S(o.Flag);
                g.Fill(x - 18, y - 3, 36, 31, Dark * .88f);
                g.Edge(x - 18, y - 3, 36, 31, active ? Aqua : Bronze);
                g.Head(n.ToString(), x, y - 3, active ? Cream : Mist, 30, .88f, true);
            }
        }
    }
    private bool WorkshopPrompt(Paint g)
    {
        if (Running)
        {
            float t = V(216) / 3600f;
            var c = t < .2f ? Coral : Gold;
            g.Box(g.W / 2 - 163, g.H - 82, 326, 63);
            g.Label(T("Braise", "Ember") + "   " + ((V(216) + 59) / 60) + " s      " + T("Feux", "Signals") + "   " + V(217) + " / 3", g.W / 2, g.H - 74, c, max: 305, center: true);
            g.Gauge(g.W / 2 - 148, g.H - 43, 296, 12, t, c);
            return true;
        }
        if (floor == 25 && !S(730))
        {
            if (toastTime > 0) { Prompt(g, toast, ""); return true; }
            if (FacingCart()) { Prompt(g, T("Pousser le wagon", "Push cart"), "X"); return true; }
            if (frame - arrival < 200 && FacingObject() == null)
            {
                Prompt(g, T("Or   Gauche et droite       Bleu   Haut et bas       D   Changer d’axe", "Gold   Left and right       Blue   Up and down       D   Switch axis"), "");
                return true;
            }
        }
        return false;
    }
}
