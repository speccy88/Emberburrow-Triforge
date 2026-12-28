namespace Emberburrow;

public sealed partial class Valbois
{
    private string Gift(int n) => n switch
    {
        0 => T("Aile de feu   ·   La vrille chargée porte plus loin.", "Fiery wing   ·   Longer reach for charged spins."),
        1 => T("Nacre   ·   Le bouclier renvoie les tirs de face.", "Shell   ·   Reflect incoming shots with the shield."),
        2 => T("Rose de rosée   ·   Les cœurs rendent aussi du mana.", "Dew rose   ·   Pick up hearts to restore magic too."),
        _ => T("Étoile   ·   Un tir ou sort bloqué par étage.", "Star   ·   Block one shot or spell per floor.")
    };
    private bool StarGuard()
    {
        if (!S(693) || V(202) != 0 || floor <= 0) return false;
        Set(202, 1);
        Pulse(FeetX, FeetY, 26, Violet);
        Play("cristal", .41f);
        Alert(T("Étoile   ·   Sort bloqué", "Star   ·   Spell blocked"), 75);
        recovery = 50;
        Log($"Star · sheltered · {Site} · frame {frame}");
        return true;
    }
    private int GateId => 680 + 2 * (floor - 21);
    private int Rescue => 690 + floor - 21;
    private Mark Footprint => area.Objects.FirstOrDefault(m => m.Kind == "pad" && m.X == (FeetX >> 4) && m.Y == (FeetY >> 4));
    private Mark MatchingPad => V(201) == Twin.Index + 1 ? area.Objects.FirstOrDefault(m => m.Kind == "pad" && m.Flag == V(200)) : null;
    private static void ForgetFootprint() { Set(200, 0); Set(201, 0); }
    private void LeaveFootprint(int x, int y)
    {
        if (Footprint is { } pad && !S(pad.Flag))
        {
            Set(200, pad.Flag);
            Set(201, Site + 1);
            Log($"Double {Site} · plate {pad.Flag} · {x},{y} · frame {frame}");
        }
        else ForgetFootprint();
    }
    private void ResolveFootprints()
    {
        if (V(200) == 0 || MatchingPad is not { } target || FeetX >> 4 != target.X || FeetY >> 4 != target.Y) return;
        SetFlag(target.Flag);
        ForgetFootprint();
        Pulse(target.X * 16 + 8, target.Y * 16 + 8, 33, Aqua);
        int band = target.Y >= 22 ? 0 : 1;
        int gate = GateId + band;
        bool clear = area.Objects.Where(m => m.Kind == "pad" && (m.Y >= 22 ? 0 : 1) == band).All(m => S(m.Flag));
        if (clear)
        {
            SetFlag(gate);
            SyncDecks();
            Play("cristal", .5f);
            Alert(band == 0 ? T("Premier pont levé !", "First bridge raised!") : T("Le chemin du refuge est libre !", "The refuge is open!"));
        }
        else
        {
            Play("lueur", .46f);
            Alert(T("Paire réunie ! Cherche l’autre motif.", "Pair complete! Find the other symbol."));
        }
        Log($"Together {Site} · {target.Flag} · gateway {gate}={clear} · frame {frame}");
    }
    private string Signpost(Mark pad)
    {
        int x = pad.X - (FeetX >> 4), y = pad.Y - (FeetY >> 4);
        if (Math.Abs(x) > Math.Abs(y)) return x < 0 ? T("ouest", "west") : T("est", "east");
        return y < 0 ? T("nord", "north") : T("sud", "south");
    }
    private string RefugeGoal()
    {
        if (S(Rescue)) return T("Retour par la porte nord", "Return through the north door");
        var friend = book.People[16 + floor - 21];
        if (MatchingPad is { } goal) return L(goal) + "   ·   " + Signpost(goal);
        if (Footprint is { } here && !S(here.Flag)) return T("D   Laisse ton reflet", "D   Leave your reflection");
        if (S(GateId + 1))
        {
            if ((FeetY >> 4) >= 12) return T("Prends le pont au nord", "Cross the north bridge");
            if (Shadow != ((floor - 21) % 2 == 1)) return T("D   Retrouve ", "D   Find ") + friend.Name;
            return T("Parle à ", "Speak to ") + friend.Name;
        }
        if (S(GateId) && (FeetY >> 4) >= 22) return T("Traverse le premier pont", "Cross the first bridge");
        var remaining = area.Objects.Where(m => m.Kind == "pad" && !S(m.Flag)).OrderByDescending(m => m.Y >= 22)
            .ThenBy(m => Range(m.X - (FeetX >> 4), m.Y - (FeetY >> 4))).FirstOrDefault();
        return remaining == null ? T("J   Les deux rives", "J   The two shores") :
            T("Dalle   ·   ", "Tile   ·   ") + L(remaining) + "   ·   " + Signpost(remaining);
    }
    private void PaintRefuge()
    {
        int i = floor - 21;
        int building = i + (Shadow && !S(Rescue) ? 4 : 0);
        // The threshold is in front of the foundation even when a resident
        // steps back slightly to keep both silhouettes visible in conversation.
        Game.Graphics.DrawWorldStanding(Image("world/house" + building, 144, 128), 0, 20 * 16 + 8 - 72, 7 * 16 - 128, footY: 5 * 16);
        if (MatchingPad is not { } target) return;
        var other = Twin.Objects.FirstOrDefault(m => m.Flag == target.Flag && m.Kind == "pad");
        if (other == null) return;
        int x = other.X * 16 + 8, y = other.Y * 16 + 8;
        Game.Graphics.DrawWorld(Image("world/double", 32, 32), 0, x - 16, y - 31 + (frame / 26) % 2);
    }
    private void FootprintLight(UiPainter p)
    {
        float s = p.GameScale;
        foreach (var pad in area.Objects)
        {
            if (pad.Kind != "pad") continue;
            var point = Game.World.PointOn(p, pad.X * 16 + 8, pad.Y * 16 + 8);
            bool on = S(pad.Flag), next = V(200) == pad.Flag;
            Color tint = on ? Aqua : pad.Index switch { 0 => Gold, 1 => Aqua, 2 => Violet, _ => Coral };
            p.Glow(point, s * 22, s * 22, tint * (on ? .14f : .19f + .08f * MathF.Sin(frame * .095f)));
            if (on || next)
            {
                for (int n = 0; n < 16; n++)
                {
                    float theta = MathF.Tau * n / 16 + frame * (next ? .041f : .013f);
                    p.Circle(point + new Vector2(MathF.Cos(theta), MathF.Sin(theta)) * s * (next ? 19 : 16), s * (next ? 1.5f : .83f), tint);
                }
            }
        }
    }
    private bool RefugePrompt(Paint g)
    {
        if (!Refuge) return false;
        if (MatchingPad is { } target)
        {
            Prompt(g, T("Reflet en place. Rejoins la dalle ", "Reflection ready. Reach the ") + L(target) + T(" sans retraverser.", " tile without crossing back."), "");
            return true;
        }
        if (Footprint is { } pad && !S(pad.Flag))
        {
            Prompt(g, T("Laisser ton reflet sur la dalle", "Leave a reflection on the tile"), "D");
            return true;
        }
        return false;
    }
}
