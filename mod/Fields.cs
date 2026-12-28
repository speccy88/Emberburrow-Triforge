namespace Emberburrow;
public sealed partial class Valbois
{
    private static bool Dusky(int site) => site is >= 17 and < 34 or >= 38 and < 42 or >= 46 and < 50 or >= 55;
    private static int In(int depth, bool dusk) => depth >= 25 ? depth + 25 + (dusk ? 5 : 0) : depth < 17 ? depth + (dusk ? 17 : 0) : depth + (depth < 21 ? 17 : 21) + (dusk ? 4 : 0);
    private static int SurfaceIndex(int site) => site >= 50 ? 25 + (site - 50) % 5 : site < 34 ? site % 17 : (site < 42 ? 17 : 21) + (site - 34) % 4;
    private bool Wild => floor >= 17;
    private bool Abbey => floor == 20;
    private bool Refuge => floor is >= 21 and < 25;
    private bool Works => floor >= 25;
    private int BellStage => S(641) ? 2 : S(640) ? 1 : 0;
    private bool RingHere => !S(642) && Shadow == (BellStage != 1);
    private readonly Dictionary<int, ModImage> originals = new();
    private readonly Dictionary<(int site, int span), bool> openedDeck = new();
    private int deckState;
    private int DeckMask => Works ? WorksMask : Refuge ? (S(GateId) ? 1 : 0) + (S(GateId + 1) ? 2 : 0) :
        Wild && !Abbey ? (S(610 + floor - 17) ? 1 : 0) + (S(Seal(floor)) ? 2 : 0) : 0;
    private void RefreshRoad()
    {
        if (Wild && !Abbey && DeckMask != deckState) SyncDecks();
    }
    private void SyncDecks()
    {
        if (!Wild || Abbey) return;
        deckState = DeckMask;
        foreach (var a in new[] { area, Twin })
        {
            if (Works)
            {
                for (int j = 0; j < a.Spans.Length; j++)
                {
                    var p = a.Spans[j];
                    PaintDeck(a, j, LinkOpen(a, j), p[0] - 1, p[1], 3, 2, $"link{a.Index}-{j}");
                }
                if (floor == 25) PaintCartBlock(a);
                continue;
            }
            if (Refuge)
            {
                for (int j = 0; j < a.Bridges.Length; j++)
                    PaintDeck(a, j, S(GateId + j), a.Bridges[j] - 1, 19 - j * 10, 3, 4, $"span{a.Index}-{j}");
                continue;
            }
            int i = floor - 17;
            bool open = S(616 + i) || (S(610 + i) && Dusky(a.Index) == (i != 1));
            PaintDeck(a, 0, open, a.Deck - 2, 12, 5, 6, "deck" + a.Index);
        }
    }
    private void PaintDeck(Area a, int span, bool open, int left, int top, int width, int height, string image)
    {
        if (openedDeck.TryGetValue((a.Index, span), out var prev) && prev == open) return;
        var world = Game.World.ModWorlds.All.FirstOrDefault(w => w.FullId == "data.m" + (a.Index + 1));
        if (world == null || a.Width < left + width || a.Height < top + height || !paint.TryGetValue(a.Index, out var map)) return;
        // Restore the authored lower picture as well as its behavior on save-state rollback.
        if (!open && !originals.ContainsKey(a.Index)) originals[a.Index] =
            ModImage.Load(Path.Combine(Game.Data.Folder, atlasNames[a.Index]), 16, 16);
        for (int y = top; y < top + height; y++)
        {
            var row = a.Grid[y].ToCharArray();
            for (int x = left; x < left + width; x++)
            {
                int n = y * a.Width + x;
                int tile = System.Buffers.Binary.BinaryPrimitives.ReadUInt16LittleEndian(map.stencil.AsSpan(2 * n)) - 1;
                if (tile < 0 || tile >= map.types.Length) continue;
                row[x] = open ? '0' : "0123456789ABCDEF"[Math.Clamp(map.types[tile], 0, 15)];
                if (!open) Game.World.Tiles.SetPicture(world, x * 16, y * 16, originals[a.Index], tile, behavior: (TileBehavior)map.types[tile]);
            }
            a.Grid[y] = new string(row);
        }
        if (open) Game.World.Tiles.SetPicture(world, left * 16, top * 16, Image("world/" + image, 16 * width, 16 * height), behavior: TileBehavior.Floor);
        openedDeck[(a.Index, span)] = open;
        Log($"Deck {a.Index} · {left},{top} · open {open} · frame {frame}");
    }
    private string RoadGoal()
    {
        if (Works) return WorkshopGoal();
        if (Refuge) return RefugeGoal();
        if (Abbey)
        {
            if (S(643)) return T("Retour par le panneau sud", "Take the south road back");
            if (S(642)) return Shadow ? T("Grelot au nord", "Bell to the north") : T("D   Retrouve le grelot", "D   Retrieve the bell");
            if (Resonating) return Counterspell();
            if (!RingHere) return T("D   Suis le Sonneur", "D   Follow the bell ringer");
            return T("Sonneur   ·   Acte ", "Bell ringer   ·   Act ") + (BellStage + 1) + " / 3";
        }
        int i = floor - 17;
        if (S(616 + i)) return T("Raccourci au nord", "Shortcut to the north");
        if (S(613 + i)) return Shadow != (i == 1) ? T("D   Entre dans l’atelier", "D   Enter the workshop") : i == 1 ? T("Citerne au nord-est", "Cistern to the northeast") : i == 0 ? T("Pressoir au nord-ouest", "Press to the northwest") : T("Fanal au nord-ouest", "Beacon to the northwest");
        if (NextRite is { } r)
        {
            if (r.Action == 6 && !S(164)) return T("Arc à l’étage 4", "Bow on floor 4");
            if (r.Action == 7 && !S(168)) return T("Bâton à l’étage 8", "Staff on floor 8");
            if (r.Action == 10 && !S(175)) return T("Givre à l’étage 15", "Frost on floor 15");
            if (r.Shadow != Shadow) return r.Shadow ? T("D   Passe dans les cendres", "D   Step into the ashes") : T("D   Retrouve le soleil", "D   Step into daylight");
            if (r.Index > 0 && FeetY >= 17 * 16) return i == 0 ? T("Prends le pont ouest", "Take the west bridge") : i == 1 ? T("Prends le pont est", "Take the east bridge") : T("Prends le pont central", "Take the middle bridge");
            return (r.Action switch { 6 => T("Arc", "Bow"), 7 => T("Bâton", "Staff"), 10 => T("Givre", "Frost"), 0 => T("Épée", "Sword"), _ => "X" }) + "   " + L(r) + (r.X > 20 ? T(" · est", " · east") : T(" · ouest", " · west"));
        }
        return T("J   Les deux rives", "J   The two shores");
    }
    private string AfterLight()
    {
        if (S(644)) return T("Valbois et Valcendre réunis", "Valbois and Valcendre united");
        if (S(225)) return Shadow ? T("D   Au puits de Valbois", "D   Well in Valbois") : T("Parle à Miette près du puits", "Speak to Miette by the well");
        if (!S(616)) return T("Panneau ouest   ·   Verger", "West sign   ·   Orchard");
        if (!S(617)) return T("Panneau est   ·   Moulin", "East sign   ·   Mill");
        if (!S(618)) return T("Panneau sud   ·   Marais", "South sign   ·   Marsh");
        if (!S(643)) return Shadow ? T("Abbaye au nord", "Abbey to the north") : T("D   Abbaye à Valcendre", "D   Abbey in Valcendre");
        if (V(27) < 16) return T("Trouve les seize stèles", "Find sixteen gravestones");
        if (!S(224)) return Shadow ? T("Va voir Oswin à l’ouest", "See Oswin in the west") : T("D   Oswin à Valcendre", "D   Oswin in Valcendre");
        return Shadow ? T("Rapporte le grelot à Miette", "Return Miette’s bell") : T("D   Miette à Valcendre", "D   Miette in Valcendre");
    }
    private void Dawn(Paint g, float x, float y, float w)
    {
        g.Box(x, y, w, 586, true);
        float cx = x + w / 2;
        g.Head(T("Au premier matin", "At first light"), cx, y + 37, Gold, w - 90, 1.6f, true);
        g.Pic("items/daybell", cx - 70, y + 95, 140, 140);
        g.Pic("portraits/12", cx - 230, y + 102, 124, 124);
        g.Pic("portraits/15", cx + 106, y + 102, 124, 124);
        g.Label(T("Au puits, Lio tire sur le vieux ruban.", "By the well, Lio tugs the old ribbon."), cx, y + 265, Cream, max: w - 95, center: true);
        g.Label(T("Le grelot sonne deux fois. Miette lui répond.", "The bell rings twice. Miette answers."), cx, y + 306, Cream, max: w - 95, center: true);
        g.Label(T("Et cette fois, l’écho vient du même côté.", "This time, the echo comes from the same side."), cx, y + 347, Cream, max: w - 95, center: true);
        g.Hint(T("16 noms retrouvés    ·    3 offrandes    ·    2 villages réunis", "16 names remembered    ·    3 offerings    ·    2 villages reunited"), cx, y + 440, Aqua, w - 110, true);
        g.Hint(T("X    Retour sur la place", "X    Back to the square"), cx, y + 512, Gold, w - 95, true);
    }
}
