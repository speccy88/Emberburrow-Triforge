namespace Emberburrow;

// One optional room in each district. All three targets can be reached from
// the hub, or individually. A wrong note restarts the pattern, never the room.
public sealed partial class Valbois
{
    private static readonly int[][] Orders = [[0, 1, 2], [2, 0, 1], [1, 2, 0], [2, 1, 0]];
    private static readonly int[] StoneX = [-32, 0, 32], StoneY = [0, -32, 0];
    private Echo echo;
    private bool bladeTouched;
    private static int EchoCount(Echo e) => Math.Clamp(V(23 + e.Index), 0, 3);
    private static int CenterX(Echo e) => e.X * 16 + 8;
    private static int CenterY(Echo e) => e.Y * 16 + 8;
    private bool NearEcho => echo != null && Range(CenterX(echo) - FeetX, CenterY(echo) - FeetY) <= 65;
    private string EchoTool(Echo e) => e.Kind == 0 ? T("Épée", "Sword") : L(book.Items[e.Kind - 1]);
    private string Pattern(Echo e)
    {
        string[] points = [T("Ouest", "West"), T("Nord", "North"), T("Est", "East")];
        return string.Join("  ·  ", Orders[e.Index].Select(i => points[i]));
    }
    private bool RingStone(int k)
    {
        int n = EchoCount(echo);
        if (n >= 3) return false;
        var order = Orders[echo.Index];
        bool match = order[n] == k;
        int step = match ? n + 1 : k == order[0] ? 1 : 0;
        Set(23 + echo.Index, step);
        Pulse(CenterX(echo) + StoneX[k], CenterY(echo) + StoneY[k], 17, match ? Aqua : Coral);
        Play(match ? "lueur" : "parry", .38f);
        Log($"Echo {echo.Depth} · {echo.Kind} · stone {k} · {step}/3 · frame {frame}");
        if (step == 3)
        {
            Found(book.Gear[44 + echo.Index]);
            Play("cristal", .41f);
        }
        return true;
    }
    private bool ArrowAtStone(int x, int y, int type)
    {
        if (echo == null || type != echo.Kind || EchoCount(echo) >= 3) return false;
        for (int k = 0; k < 3; k++)
            if (Range(x - CenterX(echo) - StoneX[k], y - CenterY(echo) - StoneY[k]) <= 11)
                return RingStone(k);
        return false;
    }
    private void EchoStones()
    {
        if (echo == null || floor != echo.Depth) return;
        int x = CenterX(echo), y = CenterY(echo), n = EchoCount(echo);
        bool slash = Game.Link.IsSwingingSword;
        if (!slash) bladeTouched = false;
        for (int k = 0; k < 3; k++)
        {
            int px = x + StoneX[k], py = y + StoneY[k];
            bool lit = Array.IndexOf(Orders[echo.Index], k) < n;
            Game.Graphics.DrawWorld(Image("world/echo" + echo.Index, 32, 32), 0, px - 16, py - 16);
            if (lit && frame % 90 == 1 && !busy) Pulse(px, py, 11, Gold);
            if (echo.Kind == 0 && slash && !bladeTouched && !busy && n < 3 && Game.Link.SwordFrames is >= 2 and <= 7)
            {
                int i = (int)Game.Link.Facing, dx = px - FeetX, dy = py - FeetY;
                int toward = dx * DirX[i] + dy * DirY[i];
                if (toward is >= 0 and <= 37 && Math.Abs(dx * DirY[i] - dy * DirX[i]) <= 13) bladeTouched = RingStone(k);
            }
        }
    }
    private void EchoHint(Paint g)
    {
        int n = EchoCount(echo);
        var sequence = Orders[echo.Index];
        for (int k = 0; k < 3; k++)
        {
            var point = Game.World.PointOn(g.P, CenterX(echo) + StoneX[k], CenterY(echo) + StoneY[k]);
            int which = Array.IndexOf(sequence, k);
            bool lit = which < n;
            float r = g.P.GameScale * 13;
            g.P.Glow(point, r * 1.1f, r * 1.1f, lit ? Gold * .41f : Violet * .12f);
            for (int j = 0; j < 22; j++)
            {
                float a = MathF.Tau * j / 22;
                g.P.Circle(point + new Vector2(MathF.Cos(a), MathF.Sin(a)) * r, g.P.GameScale * .79f, lit ? Aqua : Violet);
            }
        }
        if (n < 3)
        {
            string use = echo.Kind == 0 ? "Z" : "A";
            Prompt(g, EchoTool(echo) + "     " + Pattern(echo) + $"     {n} / 3", use);
        }
        else Prompt(g, toastTime > 0 ? toast : L(echo) + T("   ·   Accordé", "   ·   Tuned"), "");
    }
    private void EchoJournal(Paint g, float x, float y, float w)
    {
        g.Head(T("Les quatre échos", "The four echoes"), x, y, Gold, w * .63f);
        g.Hint(T("Accords", "Tuned") + "   " + book.Echoes.Count(e => EchoCount(e) == 3) + " / 4", x + w * .74f, y + 7, Aqua);
        for (int i = 0; i < 4; i++)
        {
            var e = book.Echoes[i];
            float top = y + 53 + 79 * i;
            int n = EchoCount(e);
            if (cursor == i) { g.Fill(x, top, w * .435f, 74, Bronze * .62f); g.Edge(x, top, w * .435f, 74, Trim); }
            g.Pic("items/echo" + i, x + 8, top + 7, 60, 60);
            g.Label(L(e), x + 79, top + 9, n == 3 ? Gold : Cream, max: w * .32f);
            string place = e.X < 19 ? T("Nord-ouest", "Northwest") : T("Nord-est", "Northeast");
            g.Hint($"{e.Depth:00}   ·   {place}     {n} / 3", x + 80, top + 42, Mist, w * .32f);
        }
        var selected = book.Echoes[cursor];
        float left = x + w * .473f, wd = w * .52f;
        g.Head(L(book.Areas[selected.Depth]), left, y + 60, Gold, wd);
        g.Body(T("Vise les trois sceaux depuis le centre. Une erreur recommence la série.",
                 "Aim for the three seals from the center. A wrong hit restarts the pattern."), left, y + 106, wd, Cream, .98f);
        g.Hint(EchoTool(selected), left, y + 214, Aqua, wd);
        g.Label(Pattern(selected), left, y + 245, Cream, max: wd);
        var gift = book.Gear[44 + selected.Index];
        g.Tile(left, y + 302, 74, true);
        g.Pic("items/gear" + gift.Icon, left + 3, y + 305, 68, 68);
        g.Hint(EchoCount(selected) == 3 ? T("Récompense obtenue", "Collected") : T("Récompense", "Reward"), left + 92, y + 310, Mist, wd - 98);
        g.Label(L(gift), left + 92, y + 341, Gold, max: wd - 98);
    }
}
