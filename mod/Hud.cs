namespace Emberburrow;

public sealed partial class Valbois
{
    private string Objective()
    {
        if (Wild) return RoadGoal();
        if (!S(1)) return T("Parle à Léon sur la place", "Speak to Léon in the square");
        for (int i = 1; i <= 4; i++)
            if (S(2 * i) && !S(2 * i + 1)) return T("Rapporte la flamme à Léon", "Bring the flame to Léon");
        if (floor == 0 && S(9)) return AfterLight();
        if (MirrorObjective() is { } hint) return hint;
        if (floor == 0) return T("Traverse le pont au nord", "Cross the north bridge");
        if (area.Brake != 0 && !S(40 + floor))
            return area.Brake == 1 ? T("Tire le frein à l’ouest", "Release the west brake") : T("Tire le frein à l’est", "Release the east brake");
        if (area.Boss >= 0 && !S(20 + floor)) return T("Affronte le gardien au nord", "Face the keeper to the north");
        if (floor % 4 == 0 && !S(floor / 2)) return T("Prends la lanterne au nord", "Take the lantern to the north");
        if (FeetY > 316 && area.Bend != 0) return area.Bend < 0 ? T("Contourne l’eau par l’ouest", "Go around to the west") : T("Passe par le tunnel est", "Take the east tunnel");
        return T("Rejoins la porte au nord", "Reach the north gate");
    }
    // Opt-in cross-check of the engine's own on-screen FPS, with no drawing or files
    // of its own. One AddFixed callback per HUD draw, independent of simulation ticks.
    private readonly System.Diagnostics.Stopwatch drawWatch =
        Game.Launch.Has("VALBOIS_PROFILE_RENDER") ? new() : null;
    private int drawFirst, drawCount;
    private void DrawSample()
    {
        if (!drawWatch.IsRunning) { drawFirst = frame; drawWatch.Start(); return; }
        drawCount++;
        if (drawWatch.ElapsedMilliseconds < 1000) return;
        long micros = drawWatch.ElapsedTicks * 1000000 / System.Diagnostics.Stopwatch.Frequency;
        Log($"Render {drawFirst} {frame} {drawCount} {micros}");
        drawFirst = frame; drawCount = 0;
        drawWatch.Restart();
    }

    partial void CheckPanels(Paint g);
    private void Hud(UiPainter p)
    {
        if (drawWatch != null && area != null) DrawSample();
        if (area == null || !Game.World.IsPlaying) return;
        var g = new Paint(p, root);
        CheckPanels(g);
        if (panel != Panel.None) { Menu(g); return; }
        Status(g);
        if (V(2) > 0) { Conversation(g, book.Lines[V(2)]); return; }
        if (EnemyHud(g)) return;
        if (mirrorToast > frame && toastTime > 0) { Prompt(g, toast, ""); return; }
        if (RefugePrompt(g)) return;
        if (Works && WorkshopPrompt(g)) return;
        if (NearEcho) { EchoHint(g); return; }
        var choice = FacingObject();
        if (choice != null)
        {
            string s = choice.Kind == "npc" ? T("Parler à ", "Talk to ") + L(choice) : L(choice);
            if (Refuge && choice.Kind == "npc" && S(choice.Flag)) s = T("Retourner à Valcendre", "Return to Valcendre");
            if (choice.Kind == "npc" && choice.Index == 12 && !S(8)) s = T("Lettre de Lio", "Lio’s letter");
            if (choice.Kind == "npc" && AtCounter(choice.Index) != Service.Outfit)
                s += "      E   " + ServiceName(AtCounter(choice.Index));
            Prompt(g, s, "X");
        }
        else if (toastTime > 0) Prompt(g, toast, "");
        else if (floor == 0 && !S(1)) Prompt(g, T("Flèches   Marcher      X   Parler      H   Aide", "Arrows   Move      X   Talk      H   Help"), "");
        else if (floor == 0 && Shadow && S(3) && frame - arrival < 260 && !S(690)) Prompt(g, T("Les refuges   ·   J puis gauche   ·   Volière au nord-ouest", "The refuges   ·   J then left   ·   Aviary to the northwest"), "");
        else if (floor == 0 && S(3) && !S(733) && (!Shadow || S(690)) && FeetY < 16 * 16)
            Prompt(g, T("Le dernier convoi   ·   X au feu rouge à droite de la mine", "Last train   ·   X at the red signal to the right of the mine"), "");
        else if (floor == 0 && S(220) && frame - arrival < 260) Prompt(g, T("X   Panneaux de route       S   Carte       J   Journal", "X   Road signs       S   Map       J   Journal"), "");
        else if (floor == 1 && frame - arrival < 330) Prompt(g, T("Z   Épée       A   Objet       Entrée   Sac       S   Carte", "Z   Sword       A   Item       Enter   Bag       S   Map"), "");
    }
    private void Prompt(Paint g, string s, string key)
    {
        float width = Math.Min(g.W - 80, g.WidthOf(s) + 44 + (key.Length > 0 ? 36 : 0)), x = (g.W - width) / 2, y = g.H - 68;
        g.Box(x, y, width, 45);
        if (key.Length > 0) g.Key(key, x + 13, y + 10);
        g.Label(s, g.W / 2 + (key.Length > 0 ? 14 : 0), y + 10, Cream, max: width - 30, center: true);
    }
    private void Status(Paint g)
    {
        var h = Game.Link;
        var loc = g.P.GamePoint(48, 32) / g.S;
        float edge = Math.Max(276, loc.X - 44);
        g.Box(20, 20, edge - 14, 89);
        g.Tile(30, 30, 69, true);
        g.Pic("system/portrait", 32, 32, 65, 65);
        int n = h.MaxHealth / 8;
        float gap = Math.Min(26, (edge - 113) / Math.Max(1, n));
        for (int i = 0; i < n; i++) g.Heart(111 + gap * i, 30 + Math.Max(0, (24 - gap) / 2), h.Health - 8 * i, gap - 2);
        g.Gauge(110, 58, edge - 121, 11, h.Magic / 128f, Aqua);
        g.Pic("items/hud3", 110, 72, 24, 24);
        g.Hint(h.Rupees.ToString(), 139, 74, Gold, 56);
        g.Pic("items/hud6", 183, 72, 24, 24);
        g.Hint(V(5).ToString(), 208, 74, Cream, 35);
        g.Hint(T("Niv. ", "Lv. ") + Math.Max(1, V(10)), edge - 33, 74, Mist, 54, true);
        if (Equipped is { } item)
        {
            // Custom items also occupy the engine's fixed Y slot. Align the frame with that slot.
            float x = loc.X, y = loc.Y;
            g.Box(x - 37, y - 37, 74, 74);
            g.Pic(Icon(item), x - 24, y - 25, 48, 48);
            g.Key("A", x - 37, y + 19);
        }
        if (S(1))
        {
            bool possible = CanCross(FeetX >> 4, FeetY >> 4);
            g.Box(20, 116, 53, 55);
            g.Pic("items/mirror-76", 25, 119, 44, 44, possible ? 1 : .42f);
            g.Key("D", 20, 147);
            if (Shadow) g.Edge(21, 117, 51, 53, Violet, 2);
        }
        // The engine places its counter inside the game's picture, which may
        // have black margins at non-integer window sizes.
        bool counter = g.P.Corner.Y - g.P.GameView.Top > 8 * g.P.GameScale;
        float w = 312, right = counter ? Math.Min(g.W - 122, g.P.GameView.Right / g.S - 116) : g.W - 20, left = right - w;
        g.Box(left, 20, w, 95);
        g.Head((floor == 0 || Wild ? "" : $"{floor:00}   ") + L(area), left + 17, 27, Cream, w - 36, .99f);
        g.Hint(Objective(), left + 17, 57, Shadow ? Violet : Tints[area.Zone], w - 32);
        for (int j = 0; j < 4; j++)
        {
            float xx = left + 12 + j * 29;
            g.Pic("items/lamp" + (j + 1) + "-32", xx, 78, 28, 28, S(2 * j + 2) ? 1 : .34f);
        }
        g.Key("J", right - 168, 79); g.Hint("Journal", right - 136, 81, Cream, 60);
        g.Key("L", right - 61, 79); g.Hint(T("FR", "EN"), right - 31, 81, Aqua, 23);
    }
    private static string Icon(Item item) => item.Id switch
    {
        <= 4 => "items/lamp" + item.Id + "-80",
        5 => "items/bell-76",
        6 => "items/hud8",
        7 => "items/hud9",
        8 => "items/hud4",
        9 => "items/hud5",
        _ => "items/hud7"
    };
    private const float DialogueZoom = 1.02f;
    private static float DialogueHeight(Paint g, List<string> lines) =>
        Math.Max(174, MathF.Ceiling(100 + lines.Count * g.Leading(DialogueZoom)));
    private void Conversation(Paint g, Line msg)
    {
        float w = Math.Min(g.W - 80, 874);
        var lines = g.Lines(L(msg), w - 202, DialogueZoom);
        float h = DialogueHeight(g, lines), x = (g.W - w) / 2, y = g.H - h - 32;
        int who = msg.Speaker;
        string label = who >= 0 ? book.People[who].Name : who == -2 ? T("Carnet de Lio", "Lio’s notebook") : who <= -4 ? L(book.Items[-who - 4]) : L(area);
        string pic = who >= 0 ? "portraits/" + who : who == -2 ? "items/hud7" : who <= -4 ? "items/lamp" + (-who - 3) + "-80" : "system/portrait";
        g.Box(x, y, w, h, true);
        g.Tile(x + 18, y + 18, 138, false);
        g.Pic(pic, x + 22, y + 22, 130, 130);
        g.Head(label, x + 180, y + 13, Gold, 325, 1.04f);
        if (who >= 0) g.Hint(L(book.People[who]), x + w - 30 - g.WidthOf(L(book.People[who]), UiTextSize.Small), y + 20, Mist);
        g.Body(lines, x + 180, y + 52, Cream, DialogueZoom);
        if (msg.Choice)
        {
            g.Key("X", x + w - 274, y + h - 39); g.Hint(T("Accepter", "Accept"), x + w - 239, y + h - 37, Aqua);
            g.Key("Z", x + w - 136, y + h - 39); g.Hint(T("Refuser", "Decline"), x + w - 101, y + h - 37, Cream);
        }
        else { g.Key("X", x + w - 157, y + h - 39); g.Hint(T("Continuer", "Continue"), x + w - 121, y + h - 37, Cream); }
    }
}
