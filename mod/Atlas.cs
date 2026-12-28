namespace Emberburrow;

// Each mine sector's four landings line up with the refuge its flame opens.
public sealed partial class Valbois
{
    private static readonly int[] AtlasOrder = [
        17,0,18,19,20,
        1,2,3,4,21,
        5,6,7,8,22,
        9,10,11,12,23,
        13,14,15,16,24,
        25,26,27,28,29];
    private bool Visited(int index) => index == 0 || index == Site || S(index switch
    {
        < 17 => 120 + index,
        < 34 => 320 + index - 17,
        < 42 => 630 + index - 34,
        < 50 => 660 + index - 42,
        _ => 720 + index - 50
    });
    private bool OnBridge(Area a, int x, int y)
    {
        if (a.Spans.Any(p => Math.Abs(x - p[0]) <= 1 && y >= p[1] && y < p[1] + 2)) return a.Grid[y][x] == '0';
        if (a.Deck > 0 && y is >= 12 and < 18 && Math.Abs(x - a.Deck) <= 2) return a.Grid[y][x] == '0';
        for (int j = 0; j < a.Bridges.Length; j++)
            if (Math.Abs(x - a.Bridges[j]) <= 1 && y >= 19 - j * 10 && y < 23 - j * 10) return a.Grid[y][x] == '0';
        return false;
    }
    private void ReferenceKeys(Buttons pressed)
    {
        if (pressed == Buttons.None) return;
        bool has(Buttons b) => (pressed & b) != 0;
        if (panel == Panel.Help)
        {
            if (has(Buttons.Start | Buttons.A | Buttons.B | Buttons.X | Buttons.Select | Buttons.R)) { panel = Panel.None; }
            else if (has(Buttons.Left | Buttons.Up | Buttons.Right | Buttons.Down))
                cursor = (cursor + (has(Buttons.Left | Buttons.Up) ? 2 : 1)) % 3;
        }
        else if (has(Buttons.Start | Buttons.B)) { panel = Panel.Map; cursor = 0; }
        else if (has(Buttons.X)) { panel = Panel.None; }
        else if (has(Buttons.A))
        {
            cursor = AtlasOrder[cursor]; panel = Panel.Journal; chapter = 4;
        }
        else if (has(Buttons.Y | Buttons.Select)) lookingAcross = !lookingAcross;
        else
        {
            int x = cursor % 5, y = cursor / 5;
            if (has(Buttons.Left | Buttons.Right)) x = (x + (has(Buttons.Left) ? 4 : 1)) % 5;
            if (has(Buttons.Up | Buttons.Down)) y = (y + (has(Buttons.Up) ? 5 : 1)) % 6;
            cursor = y * 5 + x;
        }
        Play("tap", .23f);
    }
    private string Access(int d, bool night)
    {
        if (d == 0) return night ? T("Traverse au miroir depuis la place de Valbois.", "Cross from the square in Valbois.") : T("Cloche de rappel dans le sac.", "Use the return bell in the bag.");
        if (d >= 25) return d switch
        {
            25 => T("Pressoir au nord-ouest du verger ensoleillé.", "Press in the northwest of the sunlit orchard."),
            26 => T("Citerne au nord-est du moulin des noyés.", "Cistern in the northeast of the Drowned Mill."),
            27 => T("Fanal au nord-ouest du marais des lucioles.", "Beacon in the northwest of Firefly Marsh."),
            28 => T("Après le cuivre, feu rouge à droite de la mine.", "Return the copper flame. Find the red signal to the right of the mine."),
            _ => T("Rallume les trois signaux du dernier convoi.", "Light all three signals on the last train.")
        };
        if (d >= 21) return (S(3 + 2 * (d - 21)) ? T("Refuge ouvert à Valcendre.", "Refuge open in Valcendre.") : T($"Rapporte la lanterne de l’étage {(d - 20) * 4}.", $"Return the lantern from floor {(d - 20) * 4}."));
        if (d == 20) return T("Au nord de Valcendre, après les quatre feux et les trois offrandes.", "North of Valcendre, after four flames and three offerings.");
        if (d >= 17) return d == 17 ? T("Panneau ouest, dans les deux villages.", "West sign in either village.") : d == 18 ? T("Panneau est, dans les deux villages.", "East sign in either village.") : T("Panneau sud, dans les deux villages.", "South sign in either village.");
        int sector = (d - 1) / 4;
        if (!S(120 + d)) return d == 1 ? T("Traverse le pont nord de Valbois.", "Cross the north bridge in Valbois.") : T($"Escalier au nord de l’étage {d - 1}.", $"North stairs of floor {d - 1}.");
        if (S(733)) return (d % 2 == 1 ? T("À la gare de Valbois, ", "Lamplight Station, ") : T("À la gare de Valcendre, ", "Shadow Platform, ")) + T("quai ", "platform ") + d + ".";
        if (V(4) == d) return T("Treuil central à Valbois.", "Central lift in Valbois.");
        if (S(690 + sector)) return T("Tunnel de ", "Talk to ") + book.People[16 + sector].Name + T($" à Valcendre, puis descends depuis l’étage {1 + 4 * sector}.", $" in Valcendre, then descend from floor {1 + 4 * sector}.");
        if (d == 4 && S(616) || d == 8 && S(617) || d == 15 && S(618)) return T("Puits au nord du ", "Shaft north of the ") + L(book.Areas[In(d == 4 ? 17 : d == 8 ? 18 : 19, false)]) + ".";
        return T("Rail de gauche à Valbois, puis descends au nord.", "Left rail in Valbois, then descend to the north.");
    }
    private void Atlas(Paint g, float x, float y, float w)
    {
        bool dark = lookingAcross != Shadow;
        int d = AtlasOrder[cursor], target = In(d, dark);
        var a = book.Areas[target];
        bool known = Visited(target);
        int visits = book.Areas.Count(v => Visited(v.Index));
        g.Box(x, y, w, 586, true);
        g.Head(T("Atlas des deux rives", "Atlas of the two shores"), x + 30, y + 21, Gold, w * .49f, 1.27f);
        g.Pic("items/mirror-76", x + w - 394, y + 15, 45, 45);
        g.Head(dark ? "Valcendre" : "Valbois", x + w - 337, y + 23, dark ? Violet : Aqua, 160);
        g.Hint(T("Cartes   ", "Maps   ") + visits + " / " + book.Areas.Length, x + w - 156, y + 30, Cream, 136);
        g.Fill(x + 22, y + 74, w - 44, 1, Bronze);
        float pane = x + w * .55f, pw = w * .45f - 27;
        float section = w * .51f, dw = section / 5 - 8;
        for (int i = 0; i < AtlasOrder.Length; i++)
        {
            int level = AtlasOrder[i], site = In(level, dark);
            bool visited = Visited(site);
            float left = x + 27 + (i % 5) * (dw + 8), top = y + 93 + (i / 5) * 70;
            bool exact = Site == site;
            bool solved = S(Seal(level));
            float fill = i == cursor ? .92f : .57f;
            g.Fill(left, top, dw, 62, Slate);
            if (visited) g.Pic("system/survey" + site, left, top, dw, 62, fill);
            else if (level >= 25) g.Pic("items/works" + (level - 25), left + dw / 2 - 21, top + 3, 42, 42, .41f);
            else if (level > 20) g.Pic("items/charm" + (level - 21), left + dw / 2 - 21, top + 3, 42, 42, .34f);
            else g.Hint("?", left + dw / 2, top + 21, Mist, 21, true);
            g.Fill(left + 2, top + 39, dw - 4, 21, Dark * .76f);
            string name = level >= 25 ? level switch
            {
                25 => T("Pressoir", "Press"),
                26 => T("Écluses", "Sluices"),
                27 => T("Fanal", "Beacon"),
                28 => T("Convoi", "Train"),
                _ => T("Gare", "Station")
            } : level == 0 ? T("Place", "Square") : level == 17 ? T("Verger", "Orchard") : level == 18 ? T("Moulin", "Mill") : level == 19 ? T("Marais", "Marsh") : level == 20 ? T("Abbaye", "Abbey") : level > 20 ? book.People[level - 5].Name : $"{level:00}";
            g.Hint(name, left + dw / 2, top + 39, visited ? Cream : Mist, dw - 10, true);
            if (solved) g.P.Circle(g.V(left + dw - 10, top + 10), 4.5f * g.S, Aqua);
            if (exact) g.Pic("system/portrait", left + 4, top + 3, 31, 31);
            g.Edge(left, top, dw, 62, i == cursor ? Gold : exact ? Cream : Bronze, i == cursor ? 3 : 1);
        }
        g.Fill(pane - 13, y + 93, 1, 410, Bronze);
        g.Head(known ? L(a) : T("À découvrir", "Undiscovered"), pane, y + 99, Gold, pw, 1.13f);
        g.Hint(L(book.Trials[d]), pane, y + 139, dark ? Violet : Aqua, pw);
        if (known)
        {
            float scale = Math.Min((pw - 2) / a.Width, 181f / a.Height);
            float mw = scale * a.Width, mh = scale * a.Height;
            g.Fill(pane, y + 174, pw, 181, Slate * .66f);
            g.Pic("system/survey" + target, pane + (pw - mw) / 2, y + 174, mw, mh);
        }
        else g.Pic("items/mirror-76", pane + pw / 2 - 56, y + 195, 112, 112, .65f);
        if (d >= 1 && d <= 16)
        {
            bool[] done = { S(180 + d), S(300 + d), S(60 + d), S(Seal(d)) };
            string[] tags = { T("Page", "Page"), T("Stèle", "Grave"), T("Coffre", "Chest"), T("Épreuve", "Trial") };
            for (int i = 0; i < 4; i++)
            {
                float l = pane + i * pw / 4;
                g.P.Circle(g.V(l + 5, y + 384), 4.5f * g.S, done[i] ? Aqua : Bronze);
                g.Hint(tags[i], l + 17, y + 373, done[i] ? Cream : Mist, pw / 4 - 19);
            }
        }
        else g.Hint(S(Seal(d)) ? T("Épreuve terminée", "Trial complete") : T("Épreuve à résoudre", "Unfinished trial"), pane, y + 373, S(Seal(d)) ? Aqua : Mist, pw);
        g.Body(Access(d, dark), pane, y + 411, pw, Cream, .92f);
        g.Fill(x + 22, y + 523, w - 44, 1, Bronze);
        g.Hint(T("Flèches   Lieu       D   Autre rive       X   Indice du journal       Entrée   Carte locale       S   Fermer",
                 "Arrows   Place       D   Other shore       X   Journal hint       Enter   Local map       S   Close"),
            x + w / 2, y + 540, Cream, w - 50, true);
    }
}
