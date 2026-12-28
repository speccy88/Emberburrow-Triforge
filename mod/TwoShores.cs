namespace Emberburrow;
public sealed partial class Valbois
{
    private string MirrorObjective()
    {
        if (!S(220)) return Shadow ? T("Parle à Miette sur la place", "Speak to Miette in the square") : T("D   Miroir vers Valcendre", "D   Mirror to Valcendre");
        if (floor == 0)
        {
            if (Shadow) return V(27) >= 4 && !S(224) && !S(220 + V(27) / 4) ? T("Oswin, à l’ouest de la place", "See Oswin west of the square") : T("D   Revenir à Valbois", "D   Return to Valbois");
            return null;
        }
        if (S(Seal(floor)))
        {
            if (Shadow) return Gorge(floor) && FeetY >= 176 ? CrossingHint() : T("D   Retour dans la mine", "D   Return to the mine");
            if (Gorge(floor) && FeetY >= 176) return T("D   Contourne le gouffre", "D   Bypass the chasm");
            return null;
        }
        if (floor == 2 && !S(42)) return Shadow ? T("D   Frein ouest de la mine", "D   West brake in the mine") : null;
        if (floor % 4 == 0 && !S(20 + floor)) return Shadow ? T("D   Gardien de la mine", "D   Mine keeper") : null;
        if (NextRite is { } r)
        {
            if (r.Action == 6 && V(13) == 0) return Shadow ? T("Flèches au sud du tapis", "Arrows by the south carpet") : T("D   Flèches au sud", "D   Arrows to the south");
            if (Shadow && FeetY >= 320 && r.Y < 20 && floor is 1 or 6 or 9 or 13)
                return T("D   Traverse par la mine", "D   Cross through the mine");
            if (Gorge(floor) && r.Y < 11 && FeetY >= 176) return Shadow ? CrossingHint() : T("D   Traverse à Valcendre", "D   Cross in Valcendre");
            if (r.Shadow != Shadow) return r.Shadow ? T("D   Cherche à Valcendre", "D   Search Valcendre") : T("D   Cherche dans la mine", "D   Search the mine");
            if (floor is 3 or 13) return T("J puis gauche   Ordre du glas", "J then left   Bell sequence");
            string dir = r.X < 12 ? T("ouest", "west") : r.X > 26 ? T("est", "east") : r.Y < 10 ? T("nord", "north") : T("centre", "center");
            string tool = r.Action switch { 6 => T("Arc", "Bow"), 7 => T("Bâton", "Staff"), 10 => T("Givre", "Frost"), 0 => T("Épée", "Sword"), _ => "X" };
            return tool + "   " + L(r) + " · " + dir;
        }
        if (floor % 4 == 0 && !S(KeeperFlag) && Shadow) return T("Veilleur au nord", "Warden to the north");
        return Shadow ? T("D   Retour à la mine", "D   Return to mine") : T("D   Veilleur à Valcendre", "D   Warden in Valcendre");
    }
    private string CrossingHint() => floor switch
    {
        7 => T("Pont ouest puis D au nord", "West bridge, then D in north"),
        11 => T("Pont est puis D au nord", "East bridge, then D in north"),
        _ => T("Pont central puis D au nord", "Middle bridge, D in north")
    };
}
