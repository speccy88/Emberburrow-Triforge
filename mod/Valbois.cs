using System.Text.Json;
using Keys = Microsoft.Xna.Framework.Input.Keys;

namespace Emberburrow;

public sealed partial class Valbois : Mod
{
    public override string Id => "Valbois";
    public override string Name => "Emberburrow · The Four Lanterns";
    public override Version Version => new(1, 0, 2);
    public override string Website => "https://github.com/speccy88/Emberburrow-Triforge/releases/tag/v1.0.2";
    public override string Description =>
        "Cross a mirror to find a missing apprentice in two versions of the same village. " +
        "Requires the companion .tfgame from About → Website and your own USA game data.\n\n" +
        "In a fresh profile, use Game data → Add a shared game… and choose Play it here. " +
        "Enable this mod on that same profile. Talk to Léon in the square with X, then press D to cross.\n\n" +
        "Leave your reflection on a switch in Valcendre while you race to its twin in Valbois. " +
        "Guide a mine cart across two sets of tracks, bend light through the Prism Crypt and bring four flames home. " +
        "Explore 30 locations on both sides of the mirror, 16 mine floors, 12 side quests and two endings.\n\n" +
        "English by default. Press L for French, H for help or J for the journal. Single player. Plays offline.";
    public override string Author => "Emberburrow";
    public override void LoadServer(ModServer server) { }

    private Catalog book;
    private string root;
    private bool english, bound;
    private Area area;
    private int floor = -1, frame, arrival, before, lastLine;
    private string toast;
    private int toastTime;
    private bool busy => !Game.World.IsPlaying || V(2) > 0 || panel != Panel.None;
    private static bool S(int n) => n > 0 && Game.Scripts.Switch(n);
    private static int V(int n) => Game.Scripts.Variable(n);
    private static void Set(int n, int value) => Game.Scripts.SetVariable(n, value);
    private static void SetFlag(int n) => Game.Scripts.SetSwitch(n, true);
    private string T(string fr, string en) => english ? en : fr;
    private string L(Pair pair) => T(pair.Fr, pair.En);
    private string FileAt(string name) => Path.Combine(root, name);
    private void Alert(string s, int delay = 135) { toast = s; toastTime = delay; }
    private void Play(string cue, float volume = .4f) => Game.Sound.PlayEffectAt(FileAt($"sounds/{cue}.wav"), volume: volume);
    private readonly Dictionary<string, ModImage> images = new();
    private ModImage Image(string id, int w = 48, int h = 48)
    {
        if (images.TryGetValue(id, out var img)) return img;
        return images[id] = ModImage.Load(FileAt(id + ".png"), w, h);
    }
    public override void Load(ModContext ctx)
    {
        root = Path.Combine(Game.Data.Folder, "zelda3_database");
        Log("Opening Valbois");
        english = ctx.Settings.Get("english", Game.Launch.Get("VALBOIS_LANGUAGE", "en") != "fr");
        if (!File.Exists(FileAt("valbois.json")))
        {
            LogWarning("Missing Emberburrow-Valbois.tfgame. Select it in Game data.");
            // Also cover quick loads and editor starts that skip file selection.
            int remaining = 900;
            Game.Events.Game.FileStarted.Subscribe(_ => remaining = 900);
            Game.Events.Frame.Ended.Subscribe(_ =>
            {
                if (remaining > 0 && Game.World.IsPlaying) remaining--;
            });
            Game.Ui.Hud.AddFixed(p =>
            {
                if (remaining <= 0 || !Game.World.IsPlaying) return;
                var g = new Paint(p, root);
                float w = Math.Min(740, g.W - 24), x = g.W / 2, y = g.H - 178;
                g.Box(x - w / 2, y, w, 154, true);
                g.Head(T("Jeu Emberburrow manquant", "Emberburrow needs its own game"), x, y + 12, Gold, w - 32, 1, true);
                g.Label("Emberburrow-Valbois.tfgame", x, y + 51, Aqua, max: w - 32, center: true);
                g.Label(T("Télécharge le fichier via le site du mod dans Mes mods.",
                    "Download it from My mods → Emberburrow → About → Website."),
                    x, y + 82, Cream, max: w - 32, center: true);
                g.Label(T("Importe-le dans Données de jeu et choisis ce profil.",
                    "In Game data, select Add a shared game… then Play it here."),
                    x, y + 112, Cream, max: w - 32, center: true);
            });
            return;
        }
        book = JsonSerializer.Deserialize<Catalog>(File.ReadAllText(FileAt("valbois.json")), new JsonSerializerOptions { PropertyNameCaseInsensitive = true });
        if (book?.Version != 4 || book.Areas.Length != 60) throw new InvalidDataException("Valbois format");
        ctx.AddControl("language", "Français / English", "Langue · Language", ControlInput.OfKey(Keys.L), null)
            .Pressed.Subscribe(() => { english = !english; ctx.Settings.Set("english", english); Alert(T("Français", "English")); });
        void Shortcut(string key, string title, Keys code, string pad, Panel which) =>
            ctx.AddControl(key, title, title, ControlInput.OfKey(code), ControlInput.OfController(pad)).Pressed.Subscribe(() => Toggle(which));
        Shortcut("journal", "Journal", Keys.J, "L2", Panel.Journal);
        Shortcut("map", "Carte / Map", Keys.K, "R2", Panel.Map);
        ctx.AddControl("equipment", "Équipement / Gear", "Équipement / Gear", ControlInput.OfKey(Keys.E), null)
            .Pressed.Subscribe(() => Toggle(Panel.Gear));
        ctx.AddControl("fieldguide", "Aide / Help", "Guide de jeu / Field guide", ControlInput.OfKey(Keys.H), null)
            .Pressed.Subscribe(() => Toggle(Panel.Help));
        ctx.AddControl("mirror", "Miroir / Mirror", "Valbois ↔ Valcendre", ControlInput.OfKey(Keys.D), null)
            .Pressed.Subscribe(RequestMirror);
        Game.Events.Input.Read.Subscribe(ButtonsRead);
        Game.Events.Game.StateLoaded.Subscribe(_ => RestoreSession());
        Game.Events.Frame.Ended.Subscribe(f => Tick((int)f.Frame));
        Game.Ui.Hud.AddUnder(Lighting);
        Game.Ui.Hud.AddFixed(Hud);
        RegisterCombat(ctx);
        audioContext = ctx;
        Log($"Loaded {book.Areas.Length} maps, {book.Lines.Length - 1} messages, seed {book.Seed}.");
    }
    private void Bind()
    {
        if (!Game.Scripts.IsRunning || Game.Scripts.Book.Events.Count == 0) return;
        var events = Game.Scripts.Book.Events;
        var messages = events.SelectMany(e => e.Pages).Select(p => p.Commands).Concat(Game.Scripts.Book.Common.Select(c => c.Commands));
        int converted = 0;
        foreach (var chain in messages)
            for (int i = 1; i < chain.Count; i++)
            {
                var start = chain[i - 1];
                if (chain[i].Op != "text" || start.Op != "variable" || start.N.Length < 5 || start.N[0] != 2) continue;
                int key = start.N[4];
                if (key <= 0 || key >= book.Lines.Length) continue;
                // The underlying runner owns the wait, branching and progression. Leave other editor text untouched.
                FollowText(key, chain[i].T);
                if (book.Lines[key].Choice) chain.RemoveAt(i--);
                else { chain[i].Op = "waitkey"; chain[i].N = [3, 5]; }
                converted++;
            }
        FollowEvents();
        ReadTilesets();
        foreach (var part in Enum.GetValues<HudPart>()) Game.Ui.Hud.SetPart(part, 0, 0, true);
        foreach (var part in new[] { HudPart.Rupees, HudPart.Bombs, HudPart.Arrows, HudPart.Keys })
            Game.Ui.Hud.HideNumber(part, true);
        Game.Ui.Hud.ArrowsPicture = HudArrows.None;
        PrepareSounds();
        Welcome();
        bound = true;
        Log($"Bound {events.Count} events and {converted} text panels.");
    }
    private void RestoreSession()
    {
        // Quick load replaces the file's variables, but a pending waitkey on
        // the same map can survive. Reuse this exact book to stop the old
        // commands and re-evaluate pages against the restored file.
        if (bound && Game.Scripts.IsRunning) Game.Scripts.Use(Game.Scripts.Book);
        floor = -1;
        area = null;
        panel = Panel.None;
        reloaded = true;
        requestMirror = false;
        lookingAcross = false;
        lastLine = 0;
        prior = Buttons.None;
        mirrorToast = 0;
    }
    private bool reloaded;
    private void Tick(int now)
    {
        if (!bound) Bind();
        frame = now;
        var world = Game.World.ModWorlds.Current;
        if (world == null || !world.Id.StartsWith('m') || !int.TryParse(world.Id.AsSpan(1), out int map) || map < 1 || map > book.Areas.Length)
        {
            if (area != null) { Quiet(); Game.Link.IsHidden = false; area = null; floor = -1; panel = Panel.None; }
            return;
        }
        Game.Link.IsHidden = true;
        if (map - 1 != area?.Index && Game.World.IsPlaying)
        {
            floor = SurfaceIndex(map - 1);
            area = book.Areas[map - 1];
            requestMirror = false; lookingAcross = false;
            FollowPaint(world);
            SyncDecks();
            arrival = frame;
            before = Game.Link.Health;
            panel = Panel.None;
            toastTime = 0;
            if (reloaded && V(2) != 0) Set(2, 0);
            Log($"Area {Site} · {area.Fr} at {Game.Link.X},{Game.Link.Y} · HP {before} · V1 {V(1)} · V4 {V(4)} · S9 {S(9)}");
            echo = Shadow ? null : book.Echoes.FirstOrDefault(e => e.Depth == floor); bladeTouched = false;
            CheckOutfit();
            EnterCombat(reloaded);
            if (!reloaded) recovery = 48;
            OnCrossing();
            reloaded = false;
        }
        if (area == null) return;
        if (Game.World.IsPlaying)
        {
            if (V(2) < 0 || V(2) >= book.Lines.Length) Set(2, 0);
            if (MirrorFrame()) return;
            if (Refuge && !busy) ResolveFootprints();
            if (Works && !busy) WorkshopTick();
            // Triforge's fourth digit shifts the native item icons past their hidden
            // HUD rectangles. Keep surplus gold at the village bank, in full 300s.
            if (Game.Link.Rupees > 960)
            {
                int deposit = (Game.Link.Rupees - 661) / 300 * 300;
                Set(12, V(12) + deposit);
                Game.Link.Rupees -= deposit;
                Alert(T($"{deposit} pièces déposées chez Ninon", $"{deposit} coins deposited with Ninon"), 200);
                Log($"Vault +{deposit} · purse {Game.Link.Rupees} · balance {V(12)}");
            }
            if (Game.Link.Health < before) Play("miaou", .26f);
            before = Game.Link.Health;
            if (lastLine != V(2))
            {
                lastLine = V(2);
                if (lastLine > 0)
                {
                    int who = book.Lines[lastLine].Speaker;
                    Play(who <= -4 ? "lantern" : "tap", who <= -4 ? .55f : .27f);
                    Log($"Line {lastLine} · frame {frame} · floor {floor} · V1 {V(1)}");
                }
            }
            if (toastTime > 0 && !busy) toastTime--;
            if (S(9) && !S(19) && !busy) panel = Panel.End;
            if (S(644) && !S(649) && !busy) panel = Panel.Dawn;
        }
        DrawActors();
        Combat();
        EnvironmentSound();
    }
}
