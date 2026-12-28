namespace Emberburrow;

public sealed partial class Valbois
{
    private enum Panel { None, Bag, Map, Journal, End, Gear, Dawn, Atlas, Help }
    private Panel panel;
    private int cursor, training = -1;
    private Buttons prior;
    private int aimAt = -99, aimDir;
    private Item Equipped => book.Items.FirstOrDefault(item => Game.Items.Mods.Equipped?.Id == "Own" + item.Id);
    private List<Item> Owned() => book.Items.Where(i => Game.Items.Mods.Owned.Any(j => j.Id == "Own" + i.Id)).ToList();
    private void Equip(Item i)
    {
        if (i == null) return;
        var item = Game.Items.Mods.Owned.FirstOrDefault(t => t.Id == "Own" + i.Id);
        if (item == null) return;
        Game.Items.Mods.Equip(item);
        Play("tap");
        Alert(L(i), 90);
    }
    private void Cycle()
    {
        if (area == null || busy) return;
        var list = Owned();
        if (list.Count > 0) Equip(list[(list.IndexOf(Equipped) + 1) % list.Count]);
    }
    private void Toggle(Panel next)
    {
        if (area == null || !Game.World.IsPlaying || V(2) != 0 || panel is Panel.End or Panel.Dawn) return;
        panel = panel == next ? Panel.None : next;
        training = -1; chapter = 0; lookingAcross = false;
        cursor = panel == Panel.Bag ? Math.Max(0, Owned().IndexOf(Equipped)) : 0;
        if (panel == Panel.Gear) { counterTab = AtCounter(Nearby()); UpdateStock(null); }
        Play("tap", .25f);
    }
    // The optional integration test sees the same inputs as a gamepad. It is absent in released builds.
    partial void Playtest(InputArgs input);
    private void ButtonsRead(InputArgs input)
    {
        Playtest(input);
        var pressed = input.Held & ~prior;
        prior = input.Held;
        if (Game.Ui.Title.IsShown || Game.Ui.FileSelect.IsAnyShown) { WelcomeInput(input, pressed); return; }
        if (area == null || !Game.World.IsPlaying) return;
        if (V(2) > 0 && V(2) < book.Lines.Length)
        {
            input.Held &= book.Lines[V(2)].Choice ? Buttons.A | Buttons.B : Buttons.A;
            return;
        }
        bool has(Buttons b) => (pressed & b) != 0;
        if (panel is Panel.Atlas or Panel.Help)
        {
            ReferenceKeys(pressed);
            input.Held = Buttons.None;
            return;
        }
        if (panel == Panel.Gear)
        {
            GearButton(pressed);
            input.Held = Buttons.None;
            return;
        }
        if (panel == Panel.None)
        {
            if (floor == 25 && has(Buttons.A) && PushCart()) { input.Held = Buttons.None; return; }
            if (has(Buttons.Start)) Toggle(Panel.Bag);
            else if (has(Buttons.Select)) RequestMirror();
            else if (has(Buttons.X)) Toggle(Panel.Map);
            else if (has(Buttons.L)) Toggle(Panel.Gear);
            else if (has(Buttons.R)) Cycle();
            input.Held &= ~(Buttons.Start | Buttons.Select | Buttons.X | Buttons.L | Buttons.R);
            if (panel == Panel.None)
            {
                // A common item is resolved a few ticks after its button. Remember
                // the requested heading even if the player immediately sidesteps.
                if (has(Buttons.Y))
                {
                    aimAt = frame;
                    aimDir = (input.Held & (Buttons.Up | Buttons.Down | Buttons.Left | Buttons.Right)) switch
                    {
                        Buttons.Up => 0,
                        Buttons.Down => 1,
                        Buttons.Left => 2,
                        Buttons.Right => 3,
                        _ => (int)Game.Link.Facing
                    };
                }
                return;
            }
        }
        else if (panel == Panel.Map && has(Buttons.Start))
        {
            panel = Panel.Atlas;
            cursor = Array.IndexOf(AtlasOrder, floor);
            Play("tap");
        }
        else if (panel == Panel.Bag && has(Buttons.R)) Toggle(Panel.Help);
        else if (panel == Panel.Dawn) { if (has(Buttons.A | Buttons.B | Buttons.Start)) { panel = Panel.None; SetFlag(649); } }
        else if (panel == Panel.End)
        {
            if (has(Buttons.A | Buttons.B | Buttons.Start)) { panel = Panel.None; SetFlag(19); }
        }
        else if (has(Buttons.Start | Buttons.Select | Buttons.B | Buttons.X) || (panel == Panel.Map && has(Buttons.A))) { panel = Panel.None; Play("tap", .22f); }
        else if (panel == Panel.Map && has(Buttons.Left | Buttons.Right | Buttons.Y)) { lookingAcross = !lookingAcross; cursor = 0; Play("tap"); }
        else if (panel == Panel.Journal && has(Buttons.Left | Buttons.Right))
        {
            chapter = (chapter + (has(Buttons.Left) ? 4 : 1)) % 5;
            cursor = chapter == 4 ? floor : chapter == 1 && floor > 0 && !Wild ? floor - 1 : 0;
            Play("tap", .22f);
        }
        else if (panel == Panel.Bag && has(Buttons.Y | Buttons.L)) Toggle(Panel.Gear);
        else if (panel == Panel.Bag && has(Buttons.Left | Buttons.Right))
        {
            training = training < 0 ? 0 : -1;
            Play("tap", .22f);
        }
        else if (panel == Panel.Bag && training >= 0)
        {
            if (has(Buttons.Up | Buttons.Down)) training = (training + (has(Buttons.Up) ? 2 : 1)) % 3;
            if (has(Buttons.A))
            {
                int stat = Training[training];
                if (V(14) > 0 && V(stat) < 6)
                {
                    Set(stat, V(stat) + 1);
                    Set(14, V(14) - 1);
                    Set(15, training + 1);
                    Play("cristal");
                }
                else Play("parry");
            }
        }
        else
        {
            var items = Owned();
            int count = panel == Panel.Journal ? EntryCount : panel == Panel.Map ? Neighbors.Length : items.Count;
            if (count > 0)
            {
                int inc = has(Buttons.Up | Buttons.Left) ? -1 : has(Buttons.Down | Buttons.Right) ? 1 : 0;
                if (inc != 0) { cursor = (cursor + count + inc) % count; Play("tap", .22f); }
                if (panel == Panel.Bag && has(Buttons.A | Buttons.Y)) { Equip(items[cursor]); panel = Panel.None; }
            }
        }
        input.Held = Buttons.None;
    }
}
