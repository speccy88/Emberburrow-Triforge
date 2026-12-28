namespace Emberburrow;
public sealed partial class Valbois
{
    private int chapter;
    private int EntryCount => chapter switch { 0 => book.Tasks.Length, 1 => book.Notes.Length, 2 => book.Prizes.Length, 4 => book.Trials.Length, _ => book.Echoes.Length };
    private void Archives(Paint g, float x, float y, float w)
    {
        bool pages = chapter == 1;
        int d = pages ? cursor + 1 : book.Prizes[cursor].Index;
        int on = pages ? 180 : 160;
        float split = w * .388f, pane = x + split + 24, wd = w - split - 28;
        int taken = pages ? V(17) : book.Prizes.Count(o => S(on + o.Index));
        g.Hint((pages ? T("Pages retrouvées", "Pages found") : T("Trophées", "Trophies")) + $"   {taken} / {EntryCount}", x + 4, y + 1, Gold);
        int top = Math.Clamp(cursor - 5, 0, Math.Max(0, EntryCount - 11));
        for (int i = top; i < Math.Min(top + 11, EntryCount); i++)
        {
            float yy = y + 37 + (i - top) * 34;
            int level = pages ? i + 1 : book.Prizes[i].Index;
            bool read = S(on + level);
            var a = book.Areas[level];
            if (i == cursor)
            {
                g.Fill(x, yy, split - 11, 33, Bronze * .65f);
                g.Edge(x, yy, split - 11, 33, Trim);
            }
            g.Hint($"{level:00}", x + 9, yy + 6, read ? Gold : Mist, 28);
            string title = pages ? L(a) : L(book.Foes[a.Boss]);
            g.Hint(S(120 + level) || read ? title : T("À découvrir", "Undiscovered"), x + 49, yy + 6, read ? Cream : Mist, split - 92);
            g.P.Circle(g.V(x + split - 27, yy + 17), 5 * g.S, read ? Aqua : Bronze);
        }
        if (EntryCount > 11) g.Fill(x + split - 6, y + 38 + top * 34, 3, 34 * (22 - EntryCount), Bronze);
        g.Fill(x + split, y, 1, 412, Bronze);
        var place = book.Areas[d];
        bool unlocked = S(on + d);
        var zone = new[] { "Town", "Mine", "Water", "Crystal", "Forge" }[place.Zone];
        g.Pic("system/" + zone, pane, y, wd, 176, unlocked ? .83f : .28f, new Rectangle(0, 128, 683, 216));
        g.Fill(pane, y + 174, wd, 2, Trim);
        g.Tile(pane + 14, y + 110, 83, unlocked);
        if (pages) g.Pic("portraits/12", pane + 17, y + 111, 78, 78);
        else if (unlocked || S(120 + d)) g.Pic("characters/foe" + place.Boss, pane + 18, y + 114, 75, 75, piece: new Rectangle(0, 0, 52, 52));
        else g.Pic("items/map-76", pane + 19, y + 114, 73, 73);
        g.Head((pages ? T("Page ", "Page ") : T("Étage ", "Floor ")) + d, pane + 6, y + 207, Gold, wd - 12);
        string excerpt = unlocked ? pages ? L(book.Notes[cursor]) : L(book.Prizes[cursor])
                                : pages ? T("Cherche le pupitre à gauche de l’escalier, au sud de la galerie.", "Find the stand left of the stairs in the south of the gallery.")
                                    : T("Bats le gardien et franchis la porte nord pour recevoir ce trophée.", "Defeat the keeper and go through the north gate to claim this trophy.");
        g.Body(excerpt, pane + 6, y + 251, wd - 14, Cream, 1);
        string footer = pages ? "Lio   ·   " + T("Carnet de mine", "Field notes") :
            unlocked ? L(book.Foes[place.Boss]) : T("Gardien de la galerie", "Gallery keeper");
        g.Hint(footer, pane + 6, y + 384, Aqua, wd - 12);
    }
    private Mark[] Neighbors => Survey.Objects.Where(o => o.Kind == "npc" && Visible(o) && (o.Index != 12 || S(8))).OrderBy(o => o.Index == 8 ? -1 : o.Index).ToArray();
}
