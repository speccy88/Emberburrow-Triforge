namespace Emberburrow;

public sealed partial class Valbois
{
    // The engine still handles file creation, writing and mirroring, saves and retries.
    // Only the US file selection cursors in work RAM are involved, never the SRAM.
    private const int Selection = 0xc8, CopyTarget = 0xca, CopySource = 0xcc;
    private string chosenName = "";
    private int letter, sending = -1;
    private bool confirmation, waitRelease;

    private void Welcome()
    {
        Game.Ui.Title.Stays = true;
        Game.Ui.Title.Replace(Title);
        Game.Ui.FileSelect.Replace(ChooseFile);
        Game.Ui.GameOver.Replace(Retry);
    }

    private void WelcomeInput(InputArgs input, Buttons pressed)
    {
        if (Game.Ui.Title.IsShown)
        {
            if ((pressed & Buttons.Start) != 0 && Game.Ui.Title.ToFileSelect()) input.Held = Buttons.None;
            return;
        }
        var files = Game.Ui.FileSelect;
        int m = Game.Memory.main_module_index, step = Game.Memory.submodule_index;
        if (m == 4 && step == 3)
        {
            input.Held = Buttons.None;
            if (sending >= 0)
            {
                if (sending % 2 == 0)
                {
                    if (sending / 2 >= chosenName.Length) input.Held = Buttons.Start;
                    else
                    {
                        int index = chosenName[sending / 2] - 'A';
                        Game.Memory.selectfile_var3 = (byte)((index % 10 + 26) % 32); // column 0 is G in the US grid.
                        Game.Memory.selectfile_var5 = (byte)(index / 10);
                        input.Held = Buttons.A;
                    }
                }
                sending++;
                return;
            }
            if ((pressed & Buttons.Start) != 0)
            {
                if (chosenName.Length == 0) chosenName = "EMBER";
                sending = 0;
                return;
            }
            if ((pressed & Buttons.Left) != 0) letter = (letter + 25) % 26;
            if ((pressed & Buttons.Right) != 0) letter = (letter + 1) % 26;
            if ((pressed & Buttons.Up) != 0) letter = letter >= 9 ? letter - 9 : letter == 8 ? 17 : letter + 18;
            if ((pressed & Buttons.Down) != 0) letter = letter < 17 ? letter + 9 : letter == 17 ? 8 : letter - 18;
            if ((pressed & Buttons.B) != 0 && chosenName.Length > 0) chosenName = chosenName[..^1];
            if ((pressed & Buttons.A) != 0 && chosenName.Length < 6) chosenName += (char)('A' + letter);
            if (pressed != Buttons.None) Play("tap", .24f);
            return;
        }
        chosenName = "";
        letter = 0;
        sending = -1;
        if (!files.IsAnyShown) { confirmation = false; return; }
        input.Held &= Buttons.Up | Buttons.Down | Buttons.A | Buttons.Start | Buttons.Select;
        bool confirm = (m == 2 && step == 5) || (m == 3 && step == 4);
        if (confirm && !confirmation)
        {
            // Default to cancel. Require a fresh, explicit confirmation in this list.
            Game.Memory.SetByte(Selection, 1);
            waitRelease = true;
        }
        if (confirm && waitRelease)
        {
            if (input.Held == Buttons.None) waitRelease = false;
            input.Held = Buttons.None;
        }
        confirmation = confirm;
        if (m == 2 && step == 3 && (input.Held & Buttons.Up) != 0 && files.Cursor < 3 &&
            !Enumerable.Range(1, files.Cursor).Any(i => files.FileExists(i)))
        {
            // In v1.0.6 scrolling up past the first source would wrap the native byte to 255.
            input.Held = Buttons.None;
            if ((pressed & Buttons.Up) != 0) Game.Memory.SetByte(Selection, 3);
        }
    }

    private void Background(Paint g, string id, float aspect, float dim)
    {
        float w = Math.Max(g.W, g.H * aspect), h = w / aspect;
        g.Fill(0, 0, g.W, g.H, Dark);
        g.Pic("system/" + id, (g.W - w) / 2, (g.H - h) / 2, w, h);
        if (dim > 0) g.Fill(0, 0, g.W, g.H, Dark * dim);
    }

    private void Title(UiPainter p)
    {
        var g = new Paint(p, root);
        Background(g, "title", 16f / 9, 0);
        float cx = g.W / 2, y = g.H * .705f;
        for (int i = 0; i < 40; i++)
        {
            float k = (frame * (.33f + i % 4 * .14f) + i * 71) % g.H;
            float x = (i * 197) % g.W + MathF.Sin(.014f * frame + i) * 15;
            if (k < g.H * .55f && Math.Abs(cx - x) < g.W * .28f) continue;
            float alpha = Math.Max(0, MathF.Sin(frame * .038f + i * .9f)) * .84f;
            g.Fill(x - 2, k - 2, 7, 7, Trim * (alpha * .52f));
            g.Fill(x, k, 3, 3, Cream * alpha);
        }
        g.Box(cx - 208, y - 9, 416, 103, true);
        g.Head(T("Les quatre lanternes", "The Four Lanterns"), cx, y + 4, Gold, 385, 1.24f, true);
        g.Key(T("Entrée", "Enter"), cx - 112, y + 51, 77);
        g.Label(T("Commencer", "Begin"), cx + 41, y + 50, Cream, max: 153, center: true);
        g.Box(cx - 101, g.H - 56, 202, 40);
        g.Hint("L     " + (english ? "Français / EN" : "FR / English"), cx, g.H - 46, Mist, 176, true);
    }

    private string DisplayFile(int n) => (n + 1) + "    " + (Game.Ui.FileSelect.FileName(n + 1)?.Trim() ?? T("Nouvelle partie", "New game"));
    private void ChooseFile(UiPainter p)
    {
        var g = new Paint(p, root);
        Background(g, "hamlet", 1.5f, .61f);
        int m = Game.Memory.main_module_index, step = Game.Memory.submodule_index;
        int selected = Game.Ui.FileSelect.Cursor;
        bool target = m == 2 && step == 4, confirm = m == 2 && step == 5 || m == 3 && step == 4;
        float w = Math.Min(g.W - 36, 994), x = (g.W - w) / 2, y = (g.H - 548) / 2;
        g.Box(x, y, w, 548, true);
        const float art = 412;
        g.Pic("system/kitten", x + 10, y + 10, art, 528);
        g.Fill(x + 10 + art, y + 9, 2, 530, Trim);
        float left = x + art + 42, right = x + w - 32, cx = (left + right) / 2, span = right - left;
        if (m == 4) { NameFile(g, left, y, span); return; }
        string title = m switch
        {
            2 when target => T("Copier vers...", "Copy to..."),
            2 when confirm => T("Confirmer la copie", "Confirm copy"),
            2 => T("Copier une partie", "Copy a file"),
            3 => T("Effacer une partie", "Erase a file"),
            _ => T("Choisis ta partie", "Choose your game")
        };
        g.Head(title, left, y + 31, Gold, span, 1.34f);
        g.Fill(left, y + 86, span, 2, Bronze);
        void Option(string text, float yy, int n, Color color, int slot = -1)
        {
            bool on = selected == n;
            float height = slot >= 0 ? 68 : 42;
            if (on)
            {
                g.Fill(left, yy, span, height, new Color(73, 48, 40));
                g.Edge(left, yy, span, height, Gold, 2);
                g.Pic("items/lamp1-80", left + 8, yy + height / 2 - 17, 34, 34);
            }
            else if (slot >= 0) g.Fill(left, yy, span, height, Slate);
            float row = yy + height / 2 - 13;
            g.Label(text, left + 51, row, on ? Cream : color, max: slot >= 0 ? span - 230 : span - 61);
            if (slot < 0 || !Game.Ui.FileSelect.FileExists(slot + 1)) return;
            int hearts = Math.Min(20, Game.Ui.FileSelect.FileHearts(slot + 1));
            for (int i = 0; i < hearts; i++) g.Heart(right - 29 - (hearts - i - 1) % 10 * 16, row + (hearts > 10 ? i / 10 * 18 - 3 : 6), 8, 14);
        }
        if (confirm)
        {
            int dst = m == 2 ? Game.Memory.Word(CopyTarget) / 2 : Game.Memory.subsubmodule_index;
            int src = Game.Memory.Word(CopySource) / 2;
            g.Head(DisplayFile(dst), left, y + 127, Cream, span);
            g.Body(m == 2 ? T("Remplacer cette partie par la copie de ", "Replace this game with a copy of ") + DisplayFile(src) + " ?"
                       : T("La progression de cette partie sera perdue. Continuer ?", "All progress in this file will be lost. Continue?"), left, y + 191, span, Mist);
            Option(T("Confirmer", "Confirm"), y + 321, 0, Coral);
            Option(T("Annuler", "Cancel"), y + 372, 1, Aqua);
        }
        else
        {
            int source = target ? Game.Memory.Word(CopySource) / 2 : -1;
            int index = 0;
            for (int i = 0; i < 3; i++)
            {
                if (target && i == source) continue;
                Option(DisplayFile(i), y + 105 + 77 * index, index, Game.Ui.FileSelect.FileExists(i + 1) ? Cream : Mist, i);
                index++;
            }
            g.Fill(left, y + 345, span, 1, Bronze);
            if (m == 1)
            {
                Option(T("Copier", "Copy"), y + 355, 3, Mist);
                Option(T("Effacer", "Erase"), y + 398, 4, Mist);
                Option("Options", y + 441, 5, Mist);
            }
            else Option(T("Annuler", "Cancel"), y + 367, index, Aqua);
        }
        g.Hint(T("Haut / Bas    Choisir        Entrée    Valider", "Up / Down    Select        Enter    Confirm"), cx, y + 497, Gold, span, true);
    }

    private void NameFile(Paint g, float left, float y, float span)
    {
        float cx = left + span / 2;
        g.Head(T("Ton nom d’aventure", "Your trail name"), left, y + 31, Gold, span, 1.34f);
        g.Fill(left, y + 86, span, 2, Bronze);
        float gap = span / 9f;
        for (int i = 0; i < 6; i++)
        {
            float x = cx + (i - 3) * (gap + 5);
            g.Tile(x, y + 112, gap, i == chosenName.Length);
            g.Head(i < chosenName.Length ? chosenName[i].ToString() : " ", x + gap / 2, y + 120, Cream, gap - 10, 1.1f, true);
        }
        for (int i = 0; i < 26; i++)
        {
            float x = left + i % 9 * gap, top = y + 213 + i / 9 * gap;
            g.Tile(x, top, gap - 5, i == letter);
            g.Head(((char)('A' + i)).ToString(), x + gap / 2 - 2, top + 8, i == letter ? Gold : Mist, gap - 11, 1, true);
        }
        g.Hint(T("Flèches    Déplacer       X    Ajouter       Z    Effacer", "Arrows    Move       X    Add       Z    Delete"), cx, y + 406, Mist, span, true);
        g.Fill(left, y + 450, span, 1, Bronze);
        g.Label(chosenName.Length > 0 ? T("Entrée    Valider", "Enter    Confirm") : T("Entrée    Garder EMBER", "Enter    Play as EMBER"), cx, y + 472, Gold, max: span, center: true);
    }

    private void Retry(UiPainter p)
    {
        var g = new Paint(p, root);
        Background(g, "Mine", 4f / 3, .48f);
        float cx = g.W / 2, y = g.H / 2;
        var retry = Game.Ui.GameOver;
        g.Box(cx - 250, y - 149, 500, retry.IsChoosing ? 299 : 108, true);
        g.Head(T("La mèche a vacillé...", "The wick flickered..."), cx, y - 116, Gold, 456, 1.28f, true);
        if (!retry.IsChoosing) return;
        string[] lines = [T("Sauvegarder et reprendre", "Save and continue"), T("Sauvegarder et quitter", "Save and quit"), T("Reprendre sans sauvegarder", "Continue without saving")];
        for (int i = 0; i < 3; i++)
        {
            bool on = (int)retry.Selected == i;
            if (on) g.Fill(cx - 218, y - 41 + i * 51, 436, 43, Slate);
            g.Label(lines[i], cx, y - 33 + i * 51, on ? Gold : Mist, max: 421, center: true);
        }
    }
}
