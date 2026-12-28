// Revisit the mines from a completed file. Solve each echo with real weapons, then ring the bell.
namespace Emberburrow;
public sealed partial class Valbois
{
    private bool missed;
    private Buttons AimEcho(int id)
    {
        if (id != 0 && Equipped?.Id != id) { useNext = id; return Tap(Buttons.Start); }
        int dx = CenterX(echo) - FeetX, dy = CenterY(echo) - FeetY;
        if (Range(dx, dy) >= 9) return Navigate(echo.X, echo.Y, false);
        if (Math.Abs(dx) > 2) return dx < 0 ? Buttons.Left : Buttons.Right;
        if (Math.Abs(dy) > 2) return dy < 0 ? Buttons.Up : Buttons.Down;
        if (Game.Link.IsSwingingSword || Game.Link.StunFrames > 0 || padFrame < rest) return Buttons.None;
        int k = !missed ? 2 : Orders[echo.Index][EchoCount(echo)];
        int dir = k == 0 ? 2 : k == 1 ? 0 : 3;
        if ((int)Game.Link.Facing != dir) return Way[dir];
        var tap = Tap(id == 0 ? Buttons.B : Buttons.Y);
        if (tap != Buttons.None) { missed = true; rest = padFrame + 49; }
        return tap;
    }
    private Buttons Secrets()
    {
        bool done = V(26) == 3;
        if (panel == Panel.Bag)
        {
            var list = Owned();
            int n = list.FindIndex(i => i.Id == useNext);
            return Tap(cursor == n ? Buttons.A : Buttons.Down);
        }
        if (floor == 0)
        {
            if (done)
            {
                Log($"CHECK {padFrame} · echoes {V(23)}/{V(24)}/{V(25)}/{V(26)} · arrows {V(13)} · hp {Game.Link.Health}");
                stopped = padFrame;
                return Buttons.None;
            }
            Target(20, "First rail");
            if ((FeetX >> 4) == 19 && (FeetY >> 4) <= 9) return Buttons.Up;
            return Navigate(19, 9, false);
        }
        if (done)
        {
            if (Equipped?.Id != 5) { useNext = 5; return Tap(Buttons.Start); }
            return Tap(Buttons.Y, 30);
        }
        var close = foes.Where(s => s.IsAlive && s.Data<Fighter>().Hp > 0)
            .OrderBy(s => Range(s.X - Game.Link.X, s.Y - Game.Link.Y)).FirstOrDefault();
        if (close != null && Range(close.X - Game.Link.X, close.Y - Game.Link.Y) < 26 && Sight(FeetX, FeetY, close.X + 8, close.Y + 14)) return Duel(close);
        if (Shadow && book.Echoes.FirstOrDefault(e => e.Depth == floor) is { } puzzle && EchoCount(puzzle) < 3)
            return Navigate(puzzle.X, puzzle.Y, false, false);
        if (echo != null && EchoCount(echo) < 3)
        {
            Target(9000 + floor, echo.Fr);
            return AimEcho(echo.Kind);
        }
        Target(floor * 100 + 5, "Go north again");
        return Navigate(19, 4, false);
    }
}
