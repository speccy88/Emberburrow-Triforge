namespace Emberburrow;
public sealed partial class Valbois
{
    // The array index is a physical location. The floor is shared between
    // two independent maps, both backed by the GD editor and its collision.
    private const int Shore = 17;
    private int Site => area?.Index ?? -1;
    private bool Shadow => Dusky(Site);
    private Area Twin => book.Areas[In(floor, !Shadow)];
    private int KeeperFlag => Abbey ? 640 + BellStage : (Shadow ? 240 : 20) + floor;
    private int WaveFlag => Abbey ? 646 + BellStage : (Shadow ? 260 : 200) + floor;
    private int Ward => floor == 16 ? 296 : 20 + floor;
    private static int Seal(int d) => d >= 25 ? 730 + d - 25 : d >= 21 ? 690 + d - 21 : d == 20 ? 643 : d >= 17 ? 616 + d - 17 : d == 0 ? 220 : (d % 4 == 0 ? 240 : 280) + d;
    private bool requestMirror, lookingAcross, riteSwing;
    private int lastCross = -100, lastRite, mirrorToast;
    private Rite[] circuit = [];
    private Rite NextRite => Array.Find(circuit, r => !S(r.Flag));
    private Area Survey => lookingAcross ? Twin : area;
    private static bool Gorge(int d) => d is 3 or 7 or 11 or 14;

    private void RequestMirror()
    {
        if (area == null || !Game.World.IsPlaying || V(2) != 0) return;
        if (panel == Panel.Atlas) { lookingAcross = !lookingAcross; Play("tap"); return; }
        if (panel == Panel.Map) { lookingAcross = !lookingAcross; cursor = 0; Play("tap"); return; }
        if (panel != Panel.None) return;
        if (!S(1)) { Alert(T("Léon a le miroir", "Léon has the mirror")); return; }
        requestMirror = true;
    }

    private bool CanCross(int x, int y)
    {
        if (area == null || floor < 0 || !Twin.Free(x, y) || Twin.Grid[y][x] == 'D') return false;
        if (!area.Free(x, y) || area.Grid[y][x] == 'D') return false;
        // Do not materialize on a transfer, chest or other blocking event, including one moved by hand.
        bool allows(Area a) => !a.Objects.Any(o => o.X == x && o.Y == y && (o.Solid || o.Kind is "gate" or "up" or "down"));
        return y > 1 && allows(Twin) && allows(area);
    }
    private void OnCrossing()
    {
        if (floor != 28 && V(216) > 0) { Set(216, 0); Set(217, 0); }
        if (Works) WorkshopArrival();
        circuit = book.Rites.Where(s => s.Depth == floor).ToArray();
        lastRite = circuit.Count(r => S(r.Flag));
        riteSwing = false;
        lastCross = frame;
        if (Game.World.IsPlaying)
        {
            Set(30, Shadow ? 1 : 0);
            // The mirror changes the projection, never the unlocked lift destination.
            Set(18, Site);
            if (!Refuge && V(200) != 0) ForgetFootprint();
        }
    }
    private bool MirrorFrame()
    {
        RefreshRoad();
        if (requestMirror)
        {
            requestMirror = false;
            if (!busy && S(1) && frame - lastCross >= 8 && Game.Link.Health > 0)
            {
                int x = FeetX >> 4, y = FeetY >> 4;
                var world = Game.World.ModWorlds.All.FirstOrDefault(o => o.Mod == null && o.Id == "m" + (Twin.Index + 1));
                if (!CanCross(x, y) || world == null)
                {
                    Play("parry", .21f);
                    mirrorToast = frame + 116;
                    Alert(T("Obstacle de l’autre côté. Essaie quelques pas plus loin.", "Blocked on the other side. Try a few steps away."), 116);
                    Log($"Mirror blocked {Site} · {x},{y}");
                }
                else
                {
                    if (Refuge) LeaveFootprint(x, y);
                    Set(29, V(29) + 1);
                    Play("miroir", .54f);
                    Log($"Mirror {Site} → {Twin.Index} · {x},{y} · frame {frame}");
                    Game.World.ModWorlds.Warp(world, world.AddExit(0, x, y - 1), Game.Link.Facing);
                    return true;
                }
            }
        }
        int count = circuit.Count(r => S(r.Flag));
        if (count != lastRite)
        {
            if (Wild) SyncDecks();
            if (count > lastRite)
            {
                Play(circuit[0].Sprite == "knell" ? "glas" : "cristal", .4f);
                if (!busy) Alert(Objective(), 145);
            }
            Log($"Circuit {floor} · {count}/{circuit.Length} · side {Site} · frame {frame}");
            lastRite = count;
        }
        return false;
    }

    private void MirrorLight(UiPainter p)
    {
        if (!S(1) || area == null || !Game.World.IsPlaying) return;
        float s = p.GameScale;
        if (Refuge) FootprintLight(p);
        if (Works) WorkshopLight(p);
        if (Shadow)
        {
            // Deterministic airborne cinders occupy the foreground. No effect on collision or AI.
            for (int i = 0; i < 36; i++)
            {
                float xx = ((i * 977 + frame * .08f) % 411 + 1) / 412f;
                float yy = 1 - ((i * 283 + frame * (.135f + i % 4 * .03f)) % 234 + 1) / 235f;
                float f = .45f + .3f * MathF.Sin(frame * .045f + i);
                var pt = new Vector2(xx * p.Width + MathF.Sin(i + .016f * frame) * s * 5, yy * p.Height);
                p.Circle(pt, s * (i % 4 == 0 ? .88f : .51f), (i % 3 == 1 ? Aqua : Coral) * f);
            }
        }
        int age = frame - lastCross;
        if (age >= 0 && age < 36 && V(29) > 0)
        {
            var pt = Game.World.PointOn(p, FeetX, FeetY - 6);
            float t = age / 36f;
            Color col = Shadow ? Violet : Gold;
            p.Glow(pt, (24 + t * 29) * s, (24 + t * 29) * s, col * ((1 - t) * .34f));
            for (int j = 0; j < 24; j++)
            {
                float a = MathF.Tau * j / 24 + t * 1.55f;
                p.Circle(pt + new Vector2(MathF.Cos(a), MathF.Sin(a) * .62f) * s * (7 + t * 39), s * 1.21f, col * (1 - t));
            }
        }
        foreach (var obj in area.Objects)
        {
            if (obj.Kind == "npc" && obj.Index is 13 or 15 && Visible(obj))
            {
                var pt = Game.World.PointOn(p, obj.X * 16 + 8, obj.Y * 16 - 3);
                p.Glow(pt, 23 * s, 22 * s, Aqua * (.18f + .065f * MathF.Sin(frame * .068f)));
            }
            if (obj.Kind != "device" || !Visible(obj)) continue;
            if (Abbey && obj.Flag != NextRite?.Flag) continue;
            bool done = S(obj.Flag);
            if (Abbey && !Resonating) continue;
            var focus = Game.World.PointOn(p, obj.X * 16 + 8, obj.Y * 16 + 3);
            var tint = done ? Aqua : Violet;
            p.Glow(focus, 22 * s, 23 * s, tint * (done ? .15f : .32f + .14f * MathF.Sin(frame * .055f)));
        }
    }
    private bool ActivateRite(Rite r)
    {
        if (r == null || r.Shadow != Shadow || S(r.Flag)) return false;
        if (r.Requires > 0 && !S(r.Requires))
        {
            Play("parry", .3f);
            Alert(Objective());
            return true;
        }
        SetFlag(r.Flag);
        if (Abbey) { Log($"Chime {r.Index + 1} · {r.Action} · {Site} · frame {frame}"); Play("glas", .53f); }
        Pulse(r.X * 16 + 8, r.Y * 16 + 5, 21, Aqua);
        if (floor == 16 && S(296) && !S(256) && guardian == null)
        {
            var i = Array.FindIndex(area.Spawns, a => a.Foe == area.Boss);
            if (i >= 0) Summon(i);
            Play("glas", .44f);
        }
        return true;
    }
    private void RiteWeapon()
    {
        if (!Game.Link.IsSwingingSword) riteSwing = false;
        var r = NextRite;
        if (busy || r == null || Shadow != r.Shadow || r.Action != 0 || riteSwing ||
            !Game.Link.IsSwingingSword || Game.Link.SwordFrames is < 2 or > 7) return;
        int i = (int)Game.Link.Facing, dx = r.X * 16 + 8 - FeetX, dy = r.Y * 16 + 8 - FeetY;
        int front = dx * DirX[i] + dy * DirY[i];
        if (front is >= -3 and <= 37 && Math.Abs(dx * DirY[i] - dy * DirX[i]) <= 14) riteSwing = ActivateRite(r);
    }
    private bool HitDevice(int x, int y, int weapon)
    {
        foreach (var r in circuit)
        {
            if (r.Shadow != Shadow || r.Action <= 0 || S(r.Flag) || Range(x - r.X * 16 - 8, y - r.Y * 16 - 8) > 11) continue;
            if (r.Action == weapon) return ActivateRite(r);
            Play("parry", .28f);
            Alert(Objective());
            return true;
        }
        return false;
    }
}
