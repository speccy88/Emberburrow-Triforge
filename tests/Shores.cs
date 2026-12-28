// Controller-only: find a path through both projections. It has no game-state writes.
namespace Emberburrow;
public sealed partial class Valbois
{
    private Buttons Use(int key)
    {
        var a = book.Areas[key / 100];
        var mark = a.Objects.First(o => o.EventId == key);
        Target(key, mark.Fr);
        return Navigate(mark.X, mark.Y, true, Dusky(a.Index));
    }
    private int nextHome = -1;
    private Buttons FindRefuges()
    {
        int index = Array.FindIndex(book.Trials, 21, 4, trial => !S(Seal(trial.Index)));
        if (Refuge)
        {
            int i = floor - 21;
            if (MatchingPad is { } goal)
            {
                Target(goal.EventId, "Second " + goal.Fr);
                return Navigate(goal.X, goal.Y, false, Shadow, true);
            }
            if (!S(GateId + 1))
            {
                bool first = S(GateId);
                var pad = area.Objects.First(p => p.Kind == "pad" && (p.Y < 22) == first && !S(p.Flag));
                if (pad == Footprint)
                {
                    if (padFrame < rest) return Buttons.None;
                    return Tap(Buttons.Select, 14);
                }
                Target(pad.EventId, pad.Fr);
                return Navigate(pad.X, pad.Y, false, Shadow, true);
            }
            if (S(Rescue)) return Use(100 * Site + 1);
            return Use(100 * In(floor, i % 2 == 1) + 9);
        }
        if (index >= 21)
        {
            nextHome = index - 21;
            return Use(1770 + nextHome);
        }
        if (plan == "refuge")
        {
            if (Shadow) return Navigate(20, 23, false);
            Log($"CHECK {padFrame} · four shelters · crossings {V(29)} · skills {V(14)}");
            stopped = padFrame;
        }
        return Buttons.None;
    }
    private Buttons CountryWalk()
    {
        if (Abbey)
        {
            if (!S(642))
            {
                bool shadow = BellStage != 1;
                if (Shadow != shadow) return Navigate(20, 17, false, shadow);
                if (guardian?.IsAlive == true)
                {
                    Target(KeeperFlag, "Bells");
                    return Navigate((guardian.X + 8) >> 4, (guardian.Y + 14) >> 4, false, shadow);
                }
            }
            if (!S(643)) return Use(4109);
            return Use(4101);
        }
        if (NextRite is { } step) return Ritual(step);
        if (!S(Seal(floor))) return Use(100 * In(floor, floor == 18) + 10);
        if (floor == 19) return Use(In(floor, true) * 100 + 1);
        return Use(In(floor, floor == 18) * 100 + 3);
    }
    private bool onlyArm;
    private Buttons Ritual(Rite r)
    {
        Target(r.EventId, r.Fr);
        if (r.Action < 0) return Use(r.EventId);
        int range = r.Action == 0 ? 1 : floor == 6 ? 4 : 2;
        int dx = r.X * 16 + 8 - FeetX, dy = (r.Y + range) * 16 + 8 - FeetY;
        if (r.Action == 6 && V(13) == 0) return Use(Abbey ? 3704 : Wild ? 3404 : (17 + floor) * 100 + 30);
        if (Shadow != r.Shadow || Range(dx, dy) >= 9) return Navigate(r.X, r.Y + range, false, r.Shadow);
        if (Math.Abs(dx) > 2) return dx < 0 ? Buttons.Left : Buttons.Right;
        if (Math.Abs(dy) > 2) return dy < 0 ? Buttons.Up : Buttons.Down;
        if (Game.Link.StunFrames > 0 || Game.Link.IsSwingingSword || padFrame < rest) return Buttons.None;
        if (r.Action > 0 && Equipped?.Id != r.Action)
        {
            useNext = r.Action; onlyArm = true; return Tap(Buttons.Start);
        }
        if ((int)Game.Link.Facing != 0) return Buttons.Up;
        var tap = Tap(r.Action == 0 ? Buttons.B : Buttons.Y);
        if (tap != Buttons.None) rest = padFrame + 44;
        return tap;
    }
    private Buttons Navigate(int tx, int ty, bool action, bool dark = false, bool lockShore = false)
    {
        int cx = FeetX >> 4, cy = FeetY >> 4, dx = tx - cx, dy = ty - cy;
        if (Math.Abs(dx) + Math.Abs(dy) <= 1 && action && dark == Shadow)
        {
            int toward = dx < 0 ? 2 : dx > 0 ? 3 : dy < 0 ? 0 : 1;
            if ((dx != 0 || dy != 0) && (int)Game.Link.Facing != toward) return Way[toward];
            return Tap(Buttons.A, 12);
        }
        if (cx == tx && cy == ty && dark == Shadow) return Buttons.None;
        var lit = book.Areas[In(floor, false)];
        var shade = book.Areas[In(floor, true)];
        bool gate(bool other, int x, int y) => !other && !Wild && (floor == 0 ? y == 8 && x >= 19 && x <= 21 : (y == 4 || y == 29) && x >= 18 && x <= 20);
        bool free(Area a, int x, int y) => a.Free(x, y) && a.Grid[y][x] != 'D';
        PriorityQueue<(int x, int y, int dir, bool other), int> queue = new();
        var cost = new int[2, area.Width, area.Height];
        queue.Enqueue((cx, cy, -1, Shadow), 1);
        bool allowed = S(1) && !lockShore;
        int dir = -1;
        while (queue.TryDequeue(out var v, out int priority))
        {
            int t = v.other ? 1 : 0;
            if (v.x == tx && v.y == ty && dark == v.other) { dir = v.dir; break; }
            if (cost[t, v.x, v.y] != 0) continue;
            cost[t, v.x, v.y] = priority;
            var here = v.other ? shade : lit;
            for (int i = 0; i < 4; i++)
            {
                int x = v.x + DirX[i], y = v.y + DirY[i], way = v.dir < 0 ? i : v.dir;
                bool target = x == tx && y == ty && dark == v.other;
                if (!target && (!free(here, x, y) || gate(v.other, x, y))) continue;
                if (cost[t, x, y] == 0) queue.Enqueue((x, y, way, v.other), priority + 1);
            }
            if (allowed && !gate(false, v.x, v.y) && free(v.other ? lit : shade, v.x, v.y) && free(here, v.x, v.y) && cost[1 - t, v.x, v.y] == 0)
                queue.Enqueue((v.x, v.y, v.dir < 0 ? 4 : v.dir, !v.other), priority + 9);
        }
        if (dir < 0) return Buttons.None;
        if (dir == 4) return Tap(Buttons.Select, 15);
        // On the revisit, carry momentum through the open bend on the ice.
        // Trying to correct every pixel here reverses the stick at the tile boundary.
        if (plan == "echo" && floor == 9 && !Shadow && cy == 10 && cx is 20 or 21 && dir == 0) return Buttons.Up;
        int offX = FeetX % 16 - 8, offY = FeetY % 16 - 8;
        if (dir <= 1 && Math.Abs(offX) > 1) return offX > 0 ? Buttons.Left : Buttons.Right;
        if (dir >= 2 && Math.Abs(offY) > 1) return offY > 0 ? Buttons.Up : Buttons.Down;
        return Way[dir];
    }
}
