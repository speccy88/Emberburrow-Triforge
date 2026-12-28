namespace Emberburrow;

public sealed partial class Valbois
{
    // V211 and V212 refer to nodes on the press rails. No action can
    // dislodge the cart, and each legal push can also be made in reverse.
    private int CartX => 14 + 3 * V(211);
    private int CartY => 24 - 3 * V(212);
    private int cartFromX, cartFromY, cartAt = -1000;
    private readonly Dictionary<int, (int x, int y)> carts = new();
    private int WorksMask => floor switch
    {
        25 => V(211) + 5 * V(212) + (S(730) ? 32 : 0),
        26 => V(214) + (S(731) ? 4 : 0),
        27 => S(732) ? 1 : 0,
        _ => 0
    };
    private bool LinkOpen(Area a, int j)
    {
        if (floor != 26) return S(Seal(floor));
        // The lower bridges alternate. The two keys latch all four bridges.
        if (S(731)) return true;
        return j == 0 && V(214) == 1 && Dusky(a.Index) ||
               j == 1 && V(214) == 2 && !Dusky(a.Index);
    }
    private void PaintCartBlock(Area a)
    {
        var w = Game.World.ModWorlds.All.FirstOrDefault(w => w.FullId == "data.m" + (a.Index + 1));
        if (w == null) return;
        void block(int x, int y, bool solid)
        {
            if (x < 0 || y < 0 || x >= a.Width || y >= a.Height) return;
            var row = a.Grid[y].ToCharArray();
            row[x] = solid ? '1' : '0';
            a.Grid[y] = new string(row);
            Game.World.Tiles.SetOutdoors(w, x * 16, y * 16, 2, 2, solid ? TileBehavior.Solid : TileBehavior.Floor);
        }
        if (carts.TryGetValue(a.Index, out var old)) block(old.x, old.y, false);
        block(CartX, CartY, true);
        carts[a.Index] = (CartX, CartY);
    }
    private bool FacingCart()
    {
        int f = (int)Game.Link.Facing;
        return (FeetX >> 4) + DirX[f] == CartX && (FeetY >> 4) + DirY[f] == CartY;
    }
    private bool PushCart()
    {
        if (!FacingCart()) return false;
        if (S(730) || frame - cartAt is >= 0 and < 16) return true;
        int f = (int)Game.Link.Facing, dx = DirX[f], dy = DirY[f];
        int nx = V(211) + dx, ny = V(212) - dy;
        bool wrong = Shadow != (dx == 0);
        if (wrong || nx < 0 || ny < 0 || nx > 4 || ny > 4 || book.Rail[4 - ny][nx] != '1')
        {
            Play("parry", .25f);
            Alert(wrong ? T("D   Change de rive pour cet axe", "D   Cross to push along this axis") :
                T("Fin du rail. Pousse de l’autre côté.", "End of track. Push from the other side."), 94);
            Log($"Cart stop {Site} · {CartX},{CartY} · dir {f} · frame {frame}");
            return true;
        }
        for (int j = 1; j <= 3; j++)
            if (!area.Free(CartX + j * dx, CartY + j * dy) || !Twin.Free(CartX + j * dx, CartY + j * dy))
            {
                Alert(T("Voie obstruée", "Track obstructed")); return true;
            }
        cartFromX = CartX; cartFromY = CartY; cartAt = frame;
        Set(211, nx); Set(212, ny);
        toastTime = 0;
        Play("essieu", .37f);
        Log($"Cart {Site} · {CartX},{CartY} · frame {frame}");
        if (nx == 4 && ny == 4)
        {
            SetFlag(730);
            Pulse(CartX * 16 + 8, CartY * 16 + 6, 36, Gold);
            Play("cristal");
            Alert(T("Pommes livrées ! Le pont est ouvert.", "Apples delivered! The bridge is open."), 165);
        }
        SyncDecks();
        return true;
    }
    private void DrawCart()
    {
        float t = Math.Clamp((frame - cartAt) / 15f, 0, 1);
        if (frame < cartAt || cartFromX == 0) t = 1;
        t = t * t * (3 - 2 * t);
        int x = 8 + (int)MathF.Round(16 * (cartFromX + (CartX - cartFromX) * t));
        int y = 15 + (int)MathF.Round(16 * (cartFromY + (CartY - cartFromY) * t));
        Game.Graphics.DrawShadow(x, y);
        Game.Graphics.DrawWorldStanding(Image(Shadow ? "world/ghostwagon" : "world/wagon"), 0, x - 24, y - 48, footY: y - 2);
    }
    private bool SignalLit(int k) => V(216) > 0 ? k < V(217) : S(733);
    private bool Running => floor == 28 && V(216) > 0;
    private int previousMask;
    private void WorkshopArrival()
    {
        cartAt = -1000;
        if (floor == 27) TraceBeam();
        previousMask = WorksMask;
        Log($"Works {Site} · state {WorksMask} · frame {frame}");
    }
    private void WorkshopTick()
    {
        if (floor == 26 && previousMask != WorksMask)
        {
            if (S(731)) { Play("cristal", .43f); Alert(T("Les deux clés ont ouvert la citerne.", "The keys have opened the cistern.")); }
            else if (V(214) > 0) { Play("ecluse", .45f); Alert(T("Le pont a changé de rive.", "The bridge has crossed worlds.")); }
            previousMask = WorksMask;
            Log($"Weir {Site} · {WorksMask} · keys {S(735)} {S(736)} · frame {frame}");
        }
        if (floor == 27 && beamCode != LensCode)
        {
            Play("prisme", .28f);
            TraceBeam();
        }
        if (!Running) return;
        int ticks = V(216);
        if (V(217) >= 3)
        {
            int elapsed = 3600 - ticks;
            if (V(218) == 0 || elapsed < V(218)) Set(218, elapsed);
            if (elapsed <= 1800 && !S(737))
            {
                SetFlag(737); Set(14, V(14) + 1);
                Alert(T("Braise intacte ! Un point de talent.", "Bright ember! One skill point."), 228);
            }
            else Alert(T("Le train repart ! Gagne la gare au nord.", "The train is running! Enter the station to the north."), 238);
            SetFlag(733);
            Set(216, 0);
            Play("vapeur", .26f);
            Log($"Express {elapsed} · best {V(218)} · frame {frame}");
        }
        else
        {
            Set(216, ticks - 1);
            if (ticks == 1)
            {
                Alert(T("Braise éteinte. Reviens à la pendule.", "Ember out. Return to the clock."), 215);
                Log($"Express expired · frame {frame}");
                Set(217, 0);
                Play("parry");
            }
        }
    }
    private string WorkshopGoal()
    {
        if (floor == 29) return Shadow ? T("Quai des étages pairs", "Even floors") : T("Quai des étages impairs", "Odd floors");
        if (floor == 28)
        {
            if (Running) return V(217) switch
            {
                0 => Shadow ? T("Signal 1   ·   ouest", "Signal 1   ·   west") : T("D   Signal ouest", "D   West signal"),
                1 => Shadow ? T("D   Après le pont ouest", "D   Past the west bridge") : T("Signal 2   ·   est", "Signal 2   ·   east"),
                _ => Shadow ? T("Signal 3   ·   nord-ouest", "Signal 3   ·   northwest") : T("D   Après le pont est", "D   Past the east bridge")
            };
            return S(733) ? T("Entrée de la gare au nord", "Station entrance to the north") : T("Pendule au sud   ·   X", "Clock to the south   ·   X");
        }
        if (S(Seal(floor)))
        {
            if (S(616 + floor - 25)) return T("Retour au sud", "Return to the south");
            if (Shadow != (floor == 26)) return T("D   Retrouve l’offrande", "D   Find the offering");
            return T("Offrande au nord", "Offering to the north");
        }
        if (floor == 25) return Shadow ? T("X   Pousser vers le haut ou le bas", "X   Push up or down") : T("X   Pousser à gauche ou à droite", "X   Push left or right");
        if (floor == 26)
        {
            if (V(214) == 0) return Shadow ? T("Roue est   ·   X puis D", "East wheel   ·   X then D") : T("Roue ouest   ·   X puis D", "West wheel   ·   X then D");
            bool west = V(214) == 1;
            if (S(west ? 735 : 736))
            {
                if (FeetY < 23 * 16) return Shadow == west ? T("Retour par le pont au sud", "Take the bridge south") : T("D   Retour au sud", "D   Return south");
                if (Shadow != west) return T("D   Cherche la seconde roue", "D   Find the second wheel");
                return west ? T("Roue est au sud", "East wheel down south") : T("Roue ouest au sud", "West wheel down south");
            }
            if (FeetY >= 21 * 16) return Shadow != west ? T("D   Rejoins le pont", "D   Find the bridge") : west ? T("Pont ouest", "West bridge") : T("Pont est", "East bridge");
            return Shadow == west ? T("D   Cherche la clé", "D   Look for the key") : west ? T("Clé de la pluie   ·   X", "Rain key   ·   X") : T("Clé du soleil   ·   X", "Sun key   ·   X");
        }
        return Shadow ? T("Glaces du haut   ·   X", "Upper mirrors   ·   X") : T("Glaces du bas   ·   X", "Lower mirrors   ·   X");
    }
}
