namespace Emberburrow;

public sealed partial class Valbois
{
    private static readonly int[] DirX = [0, 0, -1, 1], DirY = [-1, 1, 0, 0];
    private static readonly int[] SwordAngle = [0, 12, 18, 6];
    private static readonly int[] Walk = [1, 0, 2, 0];
    private static readonly int[] Slash = [-5, -4, -3, -1, 0, 2, 4, 5, 5];
    private static int FeetX => Game.Link.X + 8;
    private static int FeetY => Game.Link.Y + 16;
    private static int Blade => Math.Clamp((int)Game.Items[Equipment.Sword].Level, 1, 4);
    private bool Blocked => !S(Seal(floor)) || area.Brake != 0 && !S(40 + floor) || area.Boss >= 0 && !S(20 + floor);
    private bool Visible(Mark o) => o.Kind switch
    {
        "npc" when o.Index == 13 => !S(225),
        "npc" when o.Index == 15 => S(225),
        "npc" when o.Index >= 16 => Refuge || S(o.Flag),
        "gift" => S(642),
        "offering" => S(613 + o.Index),
        "device" when floor == 10 => o.Flag == NextRite?.Flag,
        "ore" or "relic" => !S(o.Flag),
        "stand" => S(o.Flag),
        _ => true
    };
    private Mark FacingObject()
    {
        int x = FeetX >> 4, y = FeetY >> 4, dir = (int)Game.Link.Facing;
        foreach (var o in area.Objects)
            if ((o.Kind == "stand" || Visible(o)) && o.Kind is not ("gate" or "up" or "down" or "pad") &&
                !(o.Kind is "brake" or "chest" && S(o.Flag)) &&
                (o.X == x && o.Y == y || o.X == x + DirX[dir] && o.Y == y + DirY[dir])) return o;
        return null;
    }
    private void DrawActors()
    {
        if (Refuge) PaintRefuge();
        if (floor == 25) DrawCart();
        foreach (var o in area.Objects)
        {
            int cx = o.X * 16 + 8, ground = o.Y * 16 + 16;
            if (o.Kind == "pad")
            {
                Game.Graphics.DrawWorld(Image("world/" + o.Sprite), 0, cx - 24, ground - 32);
                continue;
            }
            if (Refuge && o.Kind == "npc" && S(o.Flag))
            {
                Game.Graphics.DrawWorld(Image("world/road"), 0, cx - 24, ground - 48);
                continue;
            }
            if (Abbey && o.Kind == "device" && (!S(652 + o.Index) || S(o.Flag)))
            {
                Game.Graphics.DrawWorld(Image("world/" + (S(o.Flag) ? "awake" : "empty")), 0, cx - 24, ground - 48);
                continue;
            }
            if (o.Kind == "npc" && !Visible(o)) continue;
            if (o.Kind == "npc")
            {
                if (o.Index == 12 && !S(8))
                {
                    Game.Graphics.DrawWorld(Image("world/scroll"), 0, cx - 24, ground - 48);
                    continue;
                }
                int pose = (frame + o.Index * 29) % 150 < 32 ? 1 : 0;
                if (V(2) > 0 && book.Lines[V(2)].Speaker == o.Index) pose = (frame / 12) % 2;
                if (o.Index == 15) pose = (frame / 32) % 4;
                if (o.Index == 12) pose = V(2) > 0 && book.Lines[V(2)].Speaker == 12 ? 1 : frame % 200 < 45 ? 2 : frame % 200 > 124 ? 3 : 0;
                // A three-quarter pose leaves room for both faces when the player approaches from below.
                int dx = FeetX - cx, dy = FeetY - (ground - 8);
                int rise = Math.Clamp(Math.Min(24 - Math.Abs(dx), 36 - dy), 0, 10) * Math.Clamp(dy, 0, 8) / 8;
                int step = rise * 6 / 5;
                Game.Graphics.DrawShadow(cx + step, ground - 9 - rise);
                Game.Graphics.DrawWorld(Image("characters/" + o.Sprite, 36, 36), pose, cx - 18 + step, ground - 43 - rise, flipX: FeetX < cx + step);
                continue;
            }
            if (o.Kind == "down" && o.Index == 1)
            {
                if (Blocked) Game.Graphics.DrawWorld(Image("world/closed"), 0, cx - 24, ground - 43);
                else if (floor % 4 == 0 && !S(floor / 2)) Game.Graphics.DrawWorld(Image("world/lamp" + floor / 4), 0, cx - 24, ground - 39 + (frame / 30) % 2);
                continue;
            }
            if (!Visible(o) && o.Kind is "ore" or "relic")
            {
                Game.Graphics.DrawWorld(Image(o.Kind == "ore" ? "world/rock" : "world/empty"), 0, cx - 24, ground - 48);
                continue;
            }
            if (string.IsNullOrEmpty(o.Sprite) || !Visible(o)) continue;
            string sprite = S(o.Flag) && o.Opened.Length > 0 ? o.Opened : o.Sprite;
            if (o.Kind == "signal" && SignalLit(o.Index)) sprite = "ready";
            if (o.Kind == "wheel" && !S(731) && V(214) == o.Index) sprite = "awake";
            int lift = o.Kind switch
            {
                "stand" => 13,
                "offering" => 12 + (frame / 22) % 2,
                "relic" or "ore" => 1 + (frame / 22) % 2,
                _ => 0
            };
            if (o.Kind == "stand") Game.Graphics.DrawWorldInFront(Image("world/" + sprite), 0, cx - 24, ground - 48 - lift);
            else Game.Graphics.DrawWorld(Image("world/" + sprite), 0, cx - 24, ground - 48 - lift);
        }

        RiteWeapon();
        EchoStones();
        var hero = Game.Link;
        int dir = (int)hero.Facing, x = FeetX, y = FeetY + 2 - hero.Z;
        int row = dir == 0 ? 2 : dir == 1 ? 0 : 1;
        bool swing = hero.IsSwingingSword, charge = HeldBlade;
        int stance = swing || charge ? 3 : hero.IsWalking ? Walk[(frame / 6) % 4] : 0;
        Game.Graphics.DrawShadow(x, FeetY - 2);
        // In 1.0.6 the vanilla drawing pass advances this invulnerability timer.
        // A hidden base actor skips that entire pass, including its decrement.
        if (hero.IsHidden && Game.World.IsPlaying && hero.Blinking > 0 && panel == Panel.None)
            Game.Memory.countdown_for_blink--;
        var kitten = Image("characters/hero", 40, 36);
        Game.Graphics.DrawWorld(kitten, row * 4 + stance, x - 20, y - 36, flipX: dir == 2, flash: hero.StunFrames > 8 || hero.Blinking > 2 && frame % 8 < 2);
        if (Game.Items[Equipment.Shield].Level > 0 && !swing && !charge)
        {
            int offset = dir switch { 1 => 8, 0 => -7, _ => DirX[dir] * 7 };
            Game.Graphics.DrawWorldInFront(Image("characters/paw", 16, 16), 0, x + offset - 8, y - 17);
        }
        if (swing || charge)
        {
            int angle = (SwordAngle[dir] + BladePhase + 24) % 24;
            int sx = x + DirX[dir] * 10 + (dir == 1 ? 6 : 0), sy = y - 12 + DirY[dir] * 6;
            Game.Graphics.DrawWorldInFront(Image("characters/blade" + Blade, 64, 64), angle, sx - 32, sy - 32, flash: Charged && frame % 12 < 3);
        }
    }
}
