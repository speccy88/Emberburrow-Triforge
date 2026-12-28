namespace Emberburrow;
public sealed partial class Valbois
{
    private static readonly int[] Training = [19, 21, 22];
    private bool Ready(Quest q) => q.Flag == 12 ? V(8) >= 12 : S(q.Found);
    private void Menu(Paint g)
    {
        g.Fill(0, 0, g.W, g.H, new Color(9, 6, 18) * .73f);
        float width = Math.Min(994, g.W - 36);
        float x = (g.W - width) / 2, y = (g.H - 586) / 2;
        if (panel == Panel.Atlas) { Atlas(g, x, y, width); return; }
        if (panel == Panel.Help) { Help(g, x, y, width); return; }
        if (panel == Panel.Gear) { GearView(g, x, y, width); return; }
        if (panel == Panel.End) { Epilogue(g, x, y, width); return; }
        if (panel == Panel.Dawn) { Dawn(g, x, y, width); return; }
        g.Box(x, y, width, 586, true);
        g.Fill(x + 10, y + 10, width - 20, 61, Slate);
        string label = panel switch { Panel.Map => T("Carte locale", "Survey map"), Panel.Bag => T("Sac du mineur", "Miner’s bag"), _ => T("Journal de Valbois", "Valbois journal") };
        if (panel == Panel.Journal && chapter != 0) label = chapter == 1 ? T("Carnet de Lio", "Lio’s notebook") : T("Trophées des gardiens", "Keeper trophies");
        if (panel == Panel.Journal && chapter == 3) label = T("Échos de la mine", "Mine echoes");
        if (panel == Panel.Journal && chapter == 4) label = T("Les deux rives", "The two shores");
        if (panel == Panel.Map) label = (Dusky(Survey.Index) ? "Valcendre" : "Valbois") + "   ·   " + (lookingAcross ? T("Reflet", "Reflection") : T("Ici", "Here"));
        g.Head(label, x + 34, y + 20, Gold, width * .46f, 1.36f);
        g.Hint((floor > 0 && !Wild ? T("Étage ", "Floor ") + floor + "   ·   " : "") + L(panel == Panel.Map ? Survey : area), x + width * .52f, y + 30, Cream, width * .33f);
        for (int j = 0; j < 4; j++)
            g.Pic("items/lamp" + (j + 1) + "-80", x + width - 186 + j * 40, y + 17, 40, 40, S(2 * j + 2) ? 1 : .3f);
        g.Fill(x + 22, y + 74, width - 44, 2, Bronze);
        if (panel == Panel.Map) Map(g, x + 28, y + 94, width - 56);
        else if (panel == Panel.Bag) Bag(g, x + 28, y + 91, width - 56);
        else if (chapter == 0) Journal(g, x + 28, y + 91, width - 56);
        else if (chapter == 3) EchoJournal(g, x + 28, y + 91, width - 56);
        else if (chapter == 4) ShoreJournal(g, x + 28, y + 91, width - 56);
        else Archives(g, x + 28, y + 91, width - 56);
        g.Fill(x + 22, y + 523, width - 44, 1, Bronze);
        string hint = panel switch
        {
            Panel.Map => T("Gauche / Droite   Autre rive     Haut / Bas   Voisins     Entrée   Atlas     Z   Fermer", "Left / Right   Other shore     Up / Down   Neighbors     Enter   Atlas     Z   Close"),
            Panel.Journal => T("Haut / Bas    Choisir       Gauche / Droite    Missions, carnet, trophées, échos, rives       Z    Fermer", "Up / Down    Select       Left / Right    Quests, notes, trophies, echoes, shores       Z    Close"),
            _ => T("Haut / Bas    Choisir      Gauche / Droite   Formation    A   Équipement    X   Valider    V   Aide    Z   Fermer",
                  "Up / Down    Select      Left / Right   Training    A   Gear    X   Confirm    V   Help    Z   Close")
        };
        g.Hint(hint, x + width / 2, y + 540, Cream, width - 58, true);
    }

    private void Bag(Paint g, float x, float y, float w)
    {
        float split = x + w * .408f;
        g.Head(T("Objets", "Items"), x + 3, y, training < 0 ? Gold : Mist);
        var items = Owned();
        if (items.Count == 0)
        {
            g.Pic("system/kitten", x + 8, y + 43, 210, 262);
            g.Body(T("Léon t’attend sur la place.", "Léon is waiting for you in the square."), x + 9, y + 328, w * .33f, Cream);
        }
        int k = 0;
        foreach (var item in items)
        {
            float line = y + 40 + k * 37;
            bool picked = k == cursor && training < 0;
            if (picked) { g.Fill(x, line, w * .389f, 37, Bronze * .64f); g.Edge(x, line, w * .389f, 37, Trim); }
            if (item == Equipped) g.Fill(x + 1, line + 3, 4, 31, Aqua);
            g.Pic(Icon(item), x + 10, line + 2, 32, 32);
            string count = item.Id switch { 8 => "  × " + V(6), 9 => "  × " + V(7), 6 => "  × " + V(13), _ => "" };
            g.Label(L(item) + count, x + 49, line + 6, picked ? Gold : Cream, zoom: .92f, max: w * .31f);
            k++;
        }
        float ww = w * .59f;
        g.Fill(split - 7, y, 1, 412, Bronze);
        g.Pic("system/portrait", split + 12, y + 4, 91, 91);
        g.Head(T("Niveau ", "Level ") + Math.Max(1, V(10)), split + 122, y + 4, Cream);
        g.Hint($"{V(11)} / {16 + Math.Max(1, V(10)) * 4} XP", split + 269, y + 10, Gold);
        g.Gauge(split + 122, y + 44, ww - 145, 11, V(11) / (float)(16 + Math.Max(1, V(10)) * 4), Gold);
        g.Hint(T("Or  ", "Gold  ") + Game.Link.Rupees + T("      Minerai  ", "      Ore  ") + V(5) + T("      Dépôt  ", "      Vault  ") + V(12), split + 122, y + 64, Cream, ww - 130);
        int j = 0;
        foreach (var gear in new[] { Equipment.Sword, Equipment.Shield, Equipment.Armor })
        {
            int value = Game.Items[gear].Level;
            float left = split + 12 + j * (ww - 12) / 3;
            g.Pic(j == 0 ? "items/blade" + Blade : "items/hud" + j, left, y + 108, 43, 43, value > 0 ? 1 : .32f);
            string title = j == 0 ? T("Lame", "Blade") : j == 1 ? T("Écu", "Shield") : T("Cotte", "Mail");
            g.Hint(title + "  " + value, left + 50, y + 121, Cream, ww * .2f);
            j++;
        }
        g.Head(T("Formation", "Training"), split + 12, y + 163, training < 0 ? Mist : Gold);
        g.Hint(T("Points disponibles   ", "Unspent points   ") + V(14), split + ww * .51f, y + 170, Aqua, ww * .47f);
        string[] skills = [T("Chevalier", "Knight"), T("Éclaireuse", "Scout"), T("Arcaniste", "Arcanist")];
        string[] perks = [T("Dégâts de la lame", "Sword power"), T("Cadence et puissance de l’arc", "Bow speed and power"), T("Puissance et coût des sorts", "Spell power and cost")];
        for (int i = 0; i < 3; i++)
        {
            float top = y + 201 + 38 * i;
            if (training == i) { g.Fill(split + 8, top, ww - 8, 36, Bronze * .7f); g.Edge(split + 8, top, ww - 8, 36, Trim); }
            g.Hint(skills[i], split + 18, top + 7, Cream, ww * .23f);
            g.Hint(perks[i], split + ww * .28f, top + 7, Mist, ww * .56f);
            g.Hint($"{V(Training[i])} / 6", split + ww * .87f, top + 7, Gold);
        }
        if (items.Count > cursor)
        {
            var item = items[cursor];
            g.Fill(split + 8, y + 328, ww - 8, 83, Slate);
            g.Head(L(item), split + 22, y + 335, Gold, ww * .62f);
            if (Equipped == item) g.Hint(T("Équipé", "Equipped"), split + ww * .74f, y + 340, Aqua);
            string note = T(item.Desc, item.About);
            if (item.Id == 7) note = note.Replace("12 mana", (12 - V(22)) + " mana");
            if (item.Id == 10) note = note.Replace("16 mana", (16 - V(22)) + " mana");
            g.Hint(note, split + 22, y + 375, Cream, ww - 44);
        }
    }
    private void Journal(Paint g, float x, float y, float w)
    {
        var quests = book.Tasks.OrderBy(q => S(q.Flag) ? 2 : Ready(q) ? 0 : 1)
            .ThenBy(q => q.Index > 0 ? q.Index : q.Flag switch { 10 => 2, 11 => 3, 12 => 1, _ => 13 }).ToArray();
        int done = quests.Count(q => S(q.Flag));
        g.Hint(T($"Missions   {done} / 12", $"Quests   {done} / 12"), x + 4, y + 3, Gold);
        g.Hint(T($"Carnets   {V(17)} / 16", $"Notes   {V(17)} / 16"), x + w * .22f, y + 3, Mist, w * .16f);
        for (int i = 0; i < quests.Length; i++)
        {
            var q = quests[i];
            float row = y + 37 + 31.5f * i;
            if (i == cursor) { g.Fill(x, row, w * .4f, 31, Bronze * .6f); g.Edge(x, row, w * .4f, 31, Trim); }
            g.P.Circle(g.V(x + 14, row + 16), 5 * g.S, S(q.Flag) ? Aqua : Ready(q) ? Gold : Bronze);
            g.Hint(L(q), x + 30, row + 5, S(q.Flag) ? Aqua : Ready(q) ? Gold : Cream, w * .35f);
        }
        var active = quests[Math.Clamp(cursor, 0, quests.Length - 1)];
        bool complete = S(active.Flag), ready = Ready(active);
        float left = x + w * .422f, wd = w * .572f;
        g.Fill(left - 8, y, 1, 413, Bronze);
        g.Fill(left + 7, y + 2, wd - 4, 84, Slate);
        g.Head(T("Les quatre lanternes", "The four lanterns"), left + 24, y + 11, Gold, wd - 38, 1.06f);
        g.Label(Objective(), left + 24, y + 48, Cream, max: wd - 38);
        g.Pic("portraits/" + active.Target, left + 10, y + 103, 90, 90);
        g.Head(L(active), left + 113, y + 105, Cream, wd - 118);
        g.Hint(book.People[active.Target].Name + "   ·   " + (complete ? T("Terminée", "Completed") : ready ? T("À remettre", "Ready") : T("En cours", "In progress")), left + 113, y + 150, complete ? Aqua : Gold, wd - 118);
        string goal = T(active.GoalFr, active.GoalEn);
        if (active.Flag == 12 && !ready) goal += T($"   {V(8) / 3} / 4 raccords.", $"   {V(8) / 3} / 4 fittings.");
        if (ready) goal = T("Retourne voir ", "Return to ") + book.People[active.Target].Name +
            (active.Target == 10 ? T(" à l’étage 14.", " on floor 14.") : T(" à Valbois.", " in Valbois."));
        if (complete) goal = T("Cette mission est terminée. La récompense a été reçue.", "Quest complete. You have received your reward.");
        g.Body(goal, left + 14, y + 208, wd - 20, Cream, .98f);
        g.Fill(left + 14, y + 341, wd - 22, 1, Bronze);
        g.Hint(T("Récompense", "Reward"), left + 14, y + 353, Mist);
        g.Label(T(active.RewardFr, active.RewardEn), left + 14, y + 382, Aqua, max: wd - 22);
    }
    private void Map(Paint g, float x, float y, float w)
    {
        var survey = Survey;
        float tile = MathF.Min(11.5f, MathF.Min((w * .55f) / survey.Width, 406f / survey.Height));
        float mx = x + (w * .54f - survey.Width * tile) / 2, my = y + (410 - survey.Height * tile) / 2;
        g.Fill(mx - 5, my - 5, survey.Width * tile + 10, survey.Height * tile + 10, Dark);
        g.Edge(mx - 6, my - 6, survey.Width * tile + 12, survey.Height * tile + 12, Bronze, 2);
        g.Pic("system/survey" + survey.Index, mx, my, tile * survey.Width, tile * survey.Height, .9f);
        Color baseTile = Dusky(survey.Index) ? new Color(89, 67, 115) : floor == 0 ? new Color(78, 102, 81) : new Color(89, 78, 85);
        for (int i = 0; i < survey.Height; i++)
            for (int j = 0; j < survey.Width; j++)
            {
                char code = survey.Grid[i][j];
                if (code == '1') { g.Fill(mx + j * tile, my + i * tile, tile + .5f, tile + .5f, Dark * .54f); continue; }
                Color c = code switch { 'D' => Coral, 'E' => new Color(97, 161, 200), '9' => new Color(43, 110, 144), _ => baseTile };
                bool bridge = OnBridge(survey, j, i);
                if (bridge) c = new Color(188, 120, 48);
                g.Fill(mx + j * tile, my + i * tile, tile, tile, c * (code == '0' && !bridge ? .28f : .85f));
            }
        void mark(float xx, float yy, Color c, float radius)
        {
            var v = g.V(mx + tile * xx, my + tile * yy);
            g.P.Circle(v, tile * (radius + .15f) * g.S, Dark);
            g.P.Circle(v, tile * radius * g.S, c);
        }
        foreach (var o in survey.Objects)
        {
            if (o.Kind is "npc" or "offering" or "gift" && !Visible(o)) continue;
            if (o.Kind is "refuge" or "threshold") g.Pic("items/charm" + o.Index, mx + (o.X - .7f) * tile, my + (o.Y - .7f) * tile, tile * 2.4f, tile * 2.4f, S(o.Flag) ? 1f : .74f);
            if (o.Kind == "pad")
            {
                g.Pic("world/" + o.Sprite, mx + (o.X - 1.16f) * tile, my + (o.Y - 1.16f) * tile, tile * 3.33f, tile * 3.33f, S(o.Flag) ? .38f : 1);
                if (V(200) == o.Flag) g.Edge(mx + (o.X - .72f) * tile, my + (o.Y - .72f) * tile, tile * 2.44f, tile * 2.44f, Aqua, 2);
            }
            if (Works && o.Kind is "wheel" or "waterkey" or "focus" or "lens" or "raygate" or "clock" or "signal" or "reset")
                mark(o.X + .5f, o.Y + .5f, (o.Kind == "signal" ? SignalLit(o.Index) : o.Kind == "wheel" ? S(731) || V(214) == o.Index : S(o.Flag)) ? Aqua : Coral, .72f);
            if (o.Kind == "stop") g.Hint(o.Index.ToString(), mx + tile * (o.X + .5f), my + tile * (o.Y + .5f) - 12, S(o.Flag) ? Aqua : Mist, tile * 2, true);
            if (o.Kind is "road" or "abbey" or "workshop" or "line") mark(o.X + .5f, o.Y + .5f, Gold, .6f);
            if (o.Kind is "offering" or "gift" && !S(o.Flag)) mark(o.X + .5f, o.Y + .5f, Aqua, .82f);
            if (o.Kind == "device" && floor == 10 && o.Flag != NextRite?.Flag) continue;
            if (o.Kind == "device" && !S(o.Flag)) mark(o.X + .5f, o.Y + .5f, Coral, .72f);
            if (o.Kind == "stone" && !S(o.Flag)) mark(o.X + .5f, o.Y + .5f, Violet, .65f);
            if (o.Kind == "quiver") mark(o.X + .5f, o.Y + .5f, Aqua, .52f);
            if (o.Kind is "up" or "down" or "gate") mark(o.X + .5f, o.Y + .5f, o.Kind == "up" ? Mist : Gold, .42f);
            else if (o.Kind == "npc") mark(o.X + .5f, o.Y + .5f, o.Index == 12 && !S(8) ? Violet : Aqua, .65f);
            else if (o.Kind == "brake" && !S(o.Flag)) mark(o.X + .5f, o.Y + .5f, Coral, .64f);
            else if (o.Kind is "ore" or "relic" or "chest" && !S(o.Flag)) mark(o.X + .5f, o.Y + .5f, Violet, .55f);
        }
        if (floor == 25)
        {
            g.Edge(mx + 25.1f * tile, my + 11.1f * tile, tile * 2.8f, tile * 2.8f, S(730) ? Aqua : Gold, 2);
            g.Pic("world/" + (Dusky(survey.Index) ? "ghostwagon" : "wagon"), mx + (CartX - 1.1f) * tile, my + (CartY - 1.3f) * tile, tile * 3.2f, tile * 3.2f);
        }
        var mapEcho = survey.Index < 17 ? book.Echoes.FirstOrDefault(e => e.Depth == floor) : null;
        if (mapEcho != null) g.Pic("items/echo" + mapEcho.Index, mx + (mapEcho.X - .65f) * tile, my + (mapEcho.Y - .65f) * tile, tile * 2.3f, tile * 2.3f);
        var neighbors = Neighbors;
        var target = neighbors.Length > cursor ? neighbors[cursor] : null;
        if (target != null)
        {
            var goal = g.V(mx + (target.X + .5f) * tile, my + (target.Y + .5f) * tile);
            g.P.Glow(goal, 25 * g.S, 25 * g.S, Aqua * .44f);
            g.Edge(mx + (target.X - .78f) * tile, my + (target.Y - .78f) * tile, 2.56f * tile, 2.56f * tile, Gold, 2);
        }
        if (!lookingAcross && guardian?.IsAlive == true) mark(guardian.X / 16f + .5f, guardian.Y / 16f + .85f, Coral, .94f);
        mark(FeetX / 16f, FeetY / 16f, Color.White, .67f + .13f * MathF.Sin(frame * .13f));
        float info = x + w * .58f, ww = w * .405f;
        g.Head(T(survey.ZoneFr, survey.ZoneEn), info, y + 2, Gold, ww);
        g.Body(lookingAcross ? (CanCross(FeetX >> 4, FeetY >> 4) ? T("Miroir dégagé à cet endroit.", "Clear landing here.") : T("Passage bloqué ici.", "Crossing blocked here.")) : Objective(), info, y + 46, ww, Cream);
        string[] legend = [T("Toi", "You"), floor == 25 ? T("Wagon en place", "Parked cart") : T("Voisins", "Neighbors"), floor == 25 ? T("Quai de livraison", "Delivery dock") : T("Sorties et panneaux", "Exits and roads"), T("Retour", "Return"), T("Butin, stèles et reliques", "Loot, graves and relics"), T("Mécanisme ou gardien", "Device or keeper")];
        Color[] colors = [Color.White, Aqua, Gold, Mist, Violet, Coral];
        for (int i = 0; i < legend.Length; i++)
        {
            float yy = y + 118 + i * 35;
            g.P.Circle(g.V(info + 9, yy + 11), 6 * g.S, colors[i]);
            g.Hint(legend[i], info + 32, yy, Cream, ww - 40);
        }
        g.Fill(info, y + 334, ww, 1, Bronze);
        if (target != null)
        {
            g.Pic("portraits/" + target.Index, info, y + 343, 63, 63);
            g.Head(L(target), info + 73, y + 345, Gold, ww - 75);
            g.Hint(L(book.People[target.Index]), info + 73, y + 380, Aqua, ww - 75);
        }
        else
        {
            g.Hint(T("Dernier palier  ·  ", "Deepest landing  ·  ") + V(4), info, y + 348, Gold);
            if (mapEcho != null) g.Hint(L(mapEcho) + "  ·  " + EchoTool(mapEcho), info, y + 380, Violet, ww);
            else if (S(1)) g.Hint(T("Cloche de rappel dans le sac", "Return bell in the bag"), info, y + 380, Mist, ww);
        }
    }
    private void Epilogue(Paint g, float x, float y, float w)
    {
        g.Box(x, y, w, 586, true);
        g.Pic("system/kitten", x + 18, y + 18, 440, 550);
        float left = x + 471 + (w - 483) / 2, ww = w - 520;
        g.Pic("system/logo", left - ww / 2, y + 38, ww, ww / 3);
        g.Head(T("Tous à la maison", "Everyone is home"), left, y + 211, Gold, ww, 1.4f, true);
        for (int i = 0; i < 4; i++) g.Pic($"items/lamp{i + 1}-80", left - 158 + 80 * i, y + 260, 76, 76);
        g.Label(T("Les quatre lanternes brillent à Valbois.", "Four lanterns shine over Valbois."), left, y + 357, Cream, max: ww, center: true);
        g.Hint(T("Missions   ", "Quests   ") + book.Tasks.Count(t => S(t.Flag)) + " / 12      ·      " + T("Carnets   ", "Notes   ") + V(17) + " / 16", left, y + 417, Aqua, ww, true);
        g.Hint(T("Stèles   ", "Graves   ") + V(27) + " / 16      ·      " + T("Traversées   ", "Crossings   ") + V(29), left, y + 451, Violet, ww, true);
        g.Hint(T("X    Continuer l’aventure", "X    Continue exploring"), left, y + 506, Gold, ww, true);
    }
}
