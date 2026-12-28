// Compiled only with -p:Playtest=true on an SSD sandbox profile. This is a controller,
// not a cheat mode. All writes are to this controller's bookkeeping or the joypad.
namespace Emberburrow;
public sealed partial class Valbois
{
    private readonly string plan = Environment.GetEnvironmentVariable("VALBOIS_SCENARIO") ?? "route";
    private int pressedAt, lastTap, lastSwing, lastLocation = -1, goalId = -99, useNext, rest, delayAt, prevHp;
    private int hold, startFrame, padFrame, stopped;
    private string goalLabel;
    private static readonly Buttons[] Way = [Buttons.Up, Buttons.Down, Buttons.Left, Buttons.Right];
    private bool All => plan == "all";

    partial void Playtest(InputArgs input)
    {
        padFrame = (int)input.Frame;
        var next = Decide();
        if (hold != (int)next)
        {
            if (hold != 0) Log($"Pad {startFrame}-{padFrame - 1}:{hold}");
            hold = (int)next; startFrame = padFrame;
        }
        input.Held = next;
    }
    private Buttons Tap(Buttons choice, int gap = 4)
    {
        if (padFrame - lastTap < gap || (prior & choice) != 0) return Buttons.None;
        lastTap = padFrame;
        return choice;
    }
    private void Target(int id, string name)
    {
        if (id == goalId && name == goalLabel) return;
        goalId = id; goalLabel = name; pressedAt = padFrame;
        Log($"Goal {padFrame} · {floor} · {id} {name} · {FeetX},{FeetY} · HP {Game.Link.Health} · V1={V(1)} · V4={V(4)} · ore {V(5)} · gold {Game.Link.Rupees}");
    }
    private bool panelsChecked;
    partial void CheckPanels(Paint g)
    {
        if (plan != "layout" || panelsChecked) return;
        panelsChecked = true;
        float width = Math.Min(g.W - 80, 874) - 202;
        CheckReading(g);
        int bad = 0;
        foreach (bool en in new[] { false, true })
        {
            float tallest = 0;
            int peak = 0, grew = 0, number = 0;
            foreach (var line in book.Lines.Skip(1))
            {
                var lines = g.Lines(en ? line.En : line.Fr, width, DialogueZoom);
                float h = DialogueHeight(g, lines);
                if (h > 174) grew++;
                int rows = lines.Count;
                if (rows == 0 || rows * g.Leading(DialogueZoom) > h - 91 || h + 32 >= g.H ||
                   lines.Any(item => g.WidthOf(item, zoom: DialogueZoom) > width + 1)) bad++;
                number++;
                if (h > tallest) { tallest = h; peak = number; }
            }
            Log($"Text {(en ? "EN" : "FR")} · {number} messages · max {tallest} at {peak} · resized {grew} · clipped {bad}");
        }
    }
    private Buttons Decide()
    {
        if (stopped > 0) return Buttons.None;
        if (area == null || !Game.World.IsPlaying || padFrame < 920) return Buttons.None;
        if (padFrame % 220 == 0 || prevHp != Game.Link.Health && Game.Link.Health < 24)
        {
            prevHp = Game.Link.Health;
            Log($"Spot {padFrame} · site {Site} · feet {FeetX},{FeetY} · HP {prevHp} · {goalLabel} · {V(2)} · {panel} · left {foes.Count(f => f.IsAlive)}");
        }
        if (lastLocation != Site)
        {
            lastLocation = Site;
            goalId = -99;
            useNext = 0; onlyArm = false;
            delayAt = padFrame + 10;
        }
        if (padFrame < delayAt) return Buttons.None;
        if (plan == "trade") return Shopping();
        if (panel == Panel.End) return Tap(Buttons.A, 15);
        if (V(2) != 0)
        {
            bool refuse = book.Lines[V(2)].Choice && book.Lines[V(2)].Speaker != 1;
            return Tap(refuse ? Buttons.B : Buttons.A, 16);
        }
        if (plan == "echo") return Secrets();
        if (Works) return WalkWorks();
        if (All && S(3) && !S(734) && floor == 0) return Use(80);
        if (plan == "refuge" || All && S(618) && (floor == 0 && !S(693) || Refuge)) return FindRefuges();
        if (panel == Panel.Bag)
        {
            if (useNext > 0)
            {
                var list = Owned();
                int n = list.FindIndex(i => i.Id == useNext);
                if (n < 0) { useNext = 0; return Tap(Buttons.B); }
                return Tap(cursor == n ? Buttons.A : Buttons.Down);
            }
            if (V(14) > 0 && V(19) < 6) return Tap(training < 0 ? Buttons.Right : Buttons.A);
            return Tap(Buttons.B);
        }
        if (panel != Panel.None) return Tap(Buttons.B);
        if (useNext > 0)
        {
            if (Equipped?.Id != useNext) return Tap(Buttons.Start);
            if (onlyArm) { onlyArm = false; useNext = 0; return Buttons.None; }
            var b = Tap(Buttons.Y);
            if (b != Buttons.None) { useNext = 0; rest = padFrame + 65; }
            return b;
        }
        if (V(14) > 0 && V(19) < 6) return Tap(Buttons.Start);
        if (floor > 0 && Game.Link.Health <= 24 && padFrame >= rest)
        {
            if (V(6) > 0) useNext = 8;
            else if (V(1) > 0 && Game.Link.Magic >= 32) useNext = 1;
            if (useNext > 0) return Buttons.None;
        }
        if (floor == 0)
        {
            if (!S(1) || Enumerable.Range(1, 4).Any(n => S(n * 2) && !S(n * 2 + 1)))
                return Use(9);
            if (!S(220)) return Use(1701);
            if (All && V(27) >= 4 && !S(220 + V(27) / 4)) return Use(1702);
            if (All && S(9) && !S(616)) return Use(60);
            if (All && S(9) && !S(643)) return Use(1709);
            if (All && S(9) && S(224) && !S(225)) return Use(1701);
            if (All && S(225) && !S(644)) return Use(43);
            if (All && S(644) && ((FeetX >> 4) != 20 || (FeetY >> 4) != 24)) return Navigate(20, 24, false);
            if (All && S(225) && Shadow) return Navigate(20, 22, false);
            if (All)
            {
                foreach (var task in book.Tasks)
                    if (task.Target != 10 && Ready(task) && !S(task.Flag)) return Use(task.Target + 1);
                if ((V(9), V(5), Game.Link.Rupees) is (1, >= 2, >= 32) or (2, >= 4, >= 68) or (3, >= 5, >= 105)) return Use(2);
            }
            if (S(9))
            {
                stopped = padFrame;
                Log($"WIN {padFrame} · S9={S(9)} · lanterns={V(1)} · tasks={book.Tasks.Count(q => S(q.Flag))} · pages={V(17)} · sword={V(9)} · knight={V(19)} · level={V(10)} · kills={V(8)} · gold={Game.Link.Rupees}");
                return Buttons.None;
            }
            Target(21, "Gate");
            return Navigate(20, 8, false);
        }
        if (Resonating) return Ritual(NextRite);
        var nearby = foes.Where(s => s.IsAlive && s.Data<Fighter>().Hp > 0)
            .OrderBy(s => Range(s.X - Game.Link.X, s.Y - Game.Link.Y)).FirstOrDefault();
        if (nearby != null && Range(nearby.X - Game.Link.X, nearby.Y - Game.Link.Y) < (nearby == guardian ? 45 : 31) && Sight(FeetX, FeetY, nearby.X + 8, nearby.Y + 14))
            return Duel(nearby);
        if (Wild) return CountryWalk();
        if (All)
        {
            if (floor == 14 && (!S(13) || S(95) && !S(115))) return Use(1414);
            if (floor == 15 && S(95) && !S(115)) { Target(1502, "Go back to Raoul"); return Navigate(19, 29, false); }
            foreach (var kind in new[] { "tablet", "chest", "ore", "brake", "relic" })
            {
                var mark = book.Areas[floor].Objects.FirstOrDefault(o => o.Kind == kind);
                if (mark != null && !(kind == "tablet" ? S(180 + floor) : S(mark.Flag))) return Use(mark.EventId);
            }
        }
        if (book.Areas[floor].Brake != 0 && !S(40 + floor)) return Use(100 * floor + 10);
        if (All && !S(300 + floor)) return Use((floor + 17) * 100 + 15);
        bool needsLight = book.Areas[floor].Boss >= 0 && !S(20 + floor);
        if (needsLight && Shadow) return Navigate(19, 9, false);
        if (!needsLight && NextRite is { } r) return Ritual(r);
        bool needsDark = floor % 4 == 0 && !S(240 + floor);
        if (needsDark && !needsLight && !Shadow) return Navigate(19, 9, false, true);
        if (guardian?.IsAlive == true && !S(KeeperFlag))
        {
            Target(KeeperFlag, "Keeper");
            return Navigate((guardian.X + 8) >> 4, (guardian.Y + 14) >> 4, false, Shadow);
        }
        Target(floor * 100 + 5, "North");
        return Navigate(19, 4, false);
    }
    private Buttons Duel(Sprite s)
    {
        int dx = s.X - Game.Link.X, dy = s.Y - Game.Link.Y;
        int dir = Math.Abs(dx) > Math.Abs(dy) ? dx < 0 ? 2 : 3 : dy < 0 ? 0 : 1;
        int d = Range(dx, dy);
        if (padFrame % 100 == 0 || padFrame >= 1285 && padFrame < 1318) Log($"Pair {padFrame} · aim {dx},{dy} · {Game.Link.Facing} · swing {Game.Link.SwordFrames} · hp {s.Health} · {Game.Link.IsSwingingSword} · sword {Game.Items[Equipment.Sword].Level} · prior {prior}");
        if (padFrame - lastSwing <= 6) return Buttons.B;
        if (Game.Link.StunFrames > 0 || Game.Link.IsSwingingSword) return Buttons.None;
        int reach = s == guardian ? 27 : 19;
        if (d > reach + 5 || Math.Min(Math.Abs(dx), Math.Abs(dy)) > reach)
        {
            // A shrine or chest can block the longer leg of the diagonal.
            if (!CanMove(FeetX + DirX[dir] * 4, FeetY + DirY[dir] * 4, 6))
            {
                if (dir < 2 && dx != 0) dir = dx < 0 ? 2 : 3;
                else if (dir >= 2 && dy != 0) dir = dy < 0 ? 0 : 1;
            }
            return Way[dir];
        }
        if ((int)Game.Link.Facing != dir && d > 3) return Way[dir];
        if (padFrame - lastSwing > 17)
        {
            lastSwing = padFrame;
            return Buttons.B;
        }
        return Buttons.None;
    }
}
