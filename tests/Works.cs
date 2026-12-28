// Button-only traversal of the five paired interiors.
namespace Emberburrow;
public sealed partial class Valbois
{
    private int lastPush = -800;
    private bool badAxis;
    private Buttons WalkWorks()
    {
        if (floor == 25 && !S(730))
        {
            if (padFrame - lastPush < 24) return Buttons.None;
            int dir = (V(211), V(212)) switch
            {
                (0, 0) or (1, 0) => 3,
                (2, 0) or (2, 1) => 0,
                (2, 2) or (1, 2) => 2,
                (0, 2) or (0, 3) => 0,
                (_, 4) => 3,
                _ => -1
            };
            if (dir < 0) return Use(5004);
            if (!badAxis) dir = 0;
            int x = CartX - DirX[dir], y = CartY - DirY[dir];
            bool shade = badAxis && dir < 2;
            Target(8000 + CartX * 40 + CartY, "Cart " + dir);
            if ((FeetX >> 4) != x || (FeetY >> 4) != y || Shadow != shade)
                return Navigate(x, y, false, shade);
            if ((int)Game.Link.Facing != dir) return Way[dir];
            var key = Tap(Buttons.A, 12);
            if (key != Buttons.None) { badAxis = true; lastPush = padFrame; }
            return key;
        }
        if (floor == 26 && !S(731))
        {
            if (!S(735)) return Use(V(214) == 1 ? 5105 : 5104);
            return Use(V(214) == 2 ? 5605 : 5604);
        }
        if (floor == 27 && !S(732))
        {
            for (int j = 0; j < 4; j++) if (!S(740 + j)) return Use((j is 0 or 3 ? 5200 : 5700) + 20 + j);
            return Buttons.None;
        }
        if (floor < 28) return Use(In(floor, floor == 26) * 100 + 10);
        if (floor == 28)
        {
            if (S(733)) return Use(5309);
            if (!Running) return Use(5304);
            return V(217) switch { 0 => Use(5840), 1 => Use(5341), 2 => Use(5842), _ => Buttons.None };
        }
        if (!S(734)) return Use(5921); // Floor four is open by the first visit.
        return Use(Site * 100 + 1);
    }
}
