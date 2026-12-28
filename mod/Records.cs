namespace Emberburrow;
public sealed partial class Valbois
{
    private void ShoreJournal(Paint g, float x, float y, float w)
    {
        float split = w * .38f, pane = x + split + 24, wd = w - split - 28;
        g.Hint(T("Épreuves", "Trials") + $"    {book.Trials.Count(t => S(Seal(t.Index)))} / {book.Trials.Length}", x + 4, y + 1, Gold);
        int top = Math.Clamp(cursor - 5, 0, book.Trials.Length - 11);
        for (int i = top; i < Math.Min(top + 11, book.Trials.Length); i++)
        {
            float yy = y + 37 + (i - top) * 34;
            if (i == cursor)
            {
                g.Fill(x, yy, split - 11, 33, Bronze * .65f);
                g.Edge(x, yy, split - 11, 33, Trim);
            }
            bool known = i == 0 || i >= 17 || i <= V(4) || S(320 + i) || i == floor;
            string title = known ? L(book.Trials[i]) : T("À découvrir", "Undiscovered");
            g.Hint(i == 0 ? "•" : $"{i:00}", x + 9, yy + 6, i == floor ? Gold : Mist, 28);
            g.Hint(title, x + 48, yy + 6, known ? Cream : Mist, split - 109);
            if (i > 0 && i <= 16 && S(300 + i)) g.P.Circle(g.V(x + split - 48, yy + 17), 4.5f * g.S, Violet);
            g.P.Circle(g.V(x + split - 27, yy + 17), 5 * g.S, S(Seal(i)) ? Aqua : Bronze);
        }
        g.Fill(x + split, y, 1, 412, Bronze);
        // Scale position and height to the same eleven-row viewport.
        float page = 374f / book.Trials.Length;
        g.Fill(x + split - 6, y + 37 + top * page, 3, 11 * page, Trim);
        bool met = cursor == 0 || cursor >= 17 || cursor <= V(4) || S(320 + cursor) || cursor == floor;
        var rite = book.Trials[cursor];
        g.Tile(pane, y, 75, true);
        if (cursor > 0 && cursor <= 16 && cursor % 4 == 0 && met) g.Pic("characters/foe" + (25 + cursor / 4), pane + 3, y + 2, 69, 69, piece: new Rectangle(0, 0, 52, 52));
        else if (cursor >= 25) g.Pic("items/works" + (cursor - 25), pane + 3, y + 2, 69, 69);
        else if (cursor >= 21) g.Pic("items/charm" + (cursor - 21), pane + 3, y + 2, 69, 69);
        else if (cursor > 16) g.Pic("items/" + new[] { "leaf", "tear", "firefly", "daybell" }[cursor - 17], pane + 3, y + 2, 69, 69);
        else g.Pic("items/mirror-76", pane + 3, y + 2, 69, 69);
        g.Head(met ? L(rite) : T("Palier inconnu", "Unknown landing"), pane + 91, y + 3, Gold, wd - 96);
        g.Hint(met ? L(book.Areas[In(cursor, false)]) + "  /  " + L(book.Areas[In(cursor, true)]) : "—", pane + 92, y + 44, Violet, wd - 98);
        g.Body(met ? T(rite.HintFr, rite.HintEn) : T("Trouve le prochain escalier dans la mine.", "Find the next stairway in the mine."), pane, y + 101, wd, Cream, .98f);
        g.Fill(pane, y + 239, wd, 1, Bronze);
        if (cursor >= 25)
        {
            g.Hint(S(Seal(cursor)) ? T("Épreuve réussie", "Trial complete") : T("En cours", "In progress"), pane, y + 252, Aqua, wd - 50);
            string advice = cursor switch
            {
                25 => T("Le gong au sud-est ramène le wagon au départ. Place-toi derrière le wagon pour le pousser d’un arrêt.", "The gong to the southeast resets the cart. Stand behind it to push it one stop."),
                26 => T("La roue bleue ouvre le pont ouest dans les cendres. La roue d’or ouvre le pont est au soleil.", "Blue opens the west bridge in ashes. Gold opens the east bridge in daylight."),
                27 => T("Le dernier éclat de la luciole brille à droite de la grande salle du jour.", "The firefly’s final glimmer shines to the right of the great sunlit hall."),
                28 => T("Tu as une minute. Trente secondes ou moins rapportent un point de talent.", "You have one minute. Finish within thirty seconds to earn a skill point."),
                _ => T("Le feu à droite de la mine donne accès à la gare. La pendule du quai te ramène sur la ligne pour améliorer ton temps.", "The signal beside the mine leads to the station. Use the platform clock to try for a faster time.")
            };
            g.Body(advice, pane, y + 292, wd, Cream, .95f);
            if (cursor >= 28 && V(218) > 0) g.Hint(T("Meilleur temps   ", "Best time   ") + (V(218) / 60f).ToString("F1") + " s", pane, y + 387, Gold, wd);
            return;
        }
        if (cursor >= 21)
        {
            int n = cursor - 21;
            g.Pic("portraits/" + (n + 16), pane, y + 260, 74, 74);
            g.Head(book.People[n + 16].Name, pane + 93, y + 259, Gold, wd - 95);
            g.Hint(S(690 + n) ? T("De retour à Valcendre", "Back in Valcendre") : T($"Lanterne de l’étage {4 + 4 * n}", $"Floor {4 + 4 * n} lantern"), pane + 93, y + 300, Aqua, wd - 95);
            g.Body(Gift(n), pane, y + 345, wd, Cream, .96f);
            return;
        }
        g.Hint(T("Registre d’Oswin", "Oswin’s ledger") + $"     {V(27)} / 16", pane, y + 253, Gold, wd * .56f);
        g.Hint(T("Traversées    ", "Crossings    ") + V(29), pane + wd * .6f, y + 253, Aqua, wd * .4f);
        var soul = cursor is 0 or > 16 ? null : book.Souls[cursor - 1];
        string clue = soul != null && S(300 + cursor) ? soul.Name + "   ·   " + L(soul) : T("Une stèle par crypte. Rapporte les noms à Oswin, à l’ouest de la place de Valcendre.", "One stone per crypt. Bring the names to Oswin, west of the square in Valcendre.");
        g.Body(clue, pane, y + 293, wd, Cream, .96f);
        g.Hint(T("D   Miroir       S   Comparer les cartes", "D   Mirror       S   Compare maps"), pane, y + 384, Aqua, wd);
    }
}
