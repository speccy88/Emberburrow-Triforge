namespace Emberburrow;

public sealed partial class Valbois
{
    private readonly static Color[] Grades = [Cream, new Color(133, 212, 252), Violet, Gold];
    private string Quality(Gear item) => Unknown(item) ? T("Sceau intact", "Sealed") : item.Grade switch
    {
        0 => T("Ordinaire", "Common"),
        1 => T("Enchanté", "Enchanted"),
        2 => T("Rare", "Rare"),
        _ => T("Légendaire", "Legendary")
    };
    private string Origin(Gear item) => item.Origin switch
    {
        "shop" => T("Comptoir de Prunelle", "Prunelle’s shop"),
        "echo" => L(book.Echoes[item.Index - 44]),
        _ => (item.Origin == "drop" ? T("Trouvaille", "Drop") : T("Coffre", "Chest")) + "   ·   " + L(book.Areas[item.Depth])
    };
    private string EmptyStock() => counterTab switch
    {
        Service.Study => T("Aucun objet à identifier.", "There’s nothing to identify."),
        Service.Market => T("Le prochain arrivage dépend du palier le plus profond que tu as atteint.", "Further shipments depend on the deepest landing you reach."),
        Service.Sell => T("Retire une pièce avant de la vendre.", "Unequip an item before selling it."),
        Service.Store => T("Ninon garde les pièces que tu ne portes pas.", "Ninon stores gear you aren’t wearing."),
        _ => T("Ouvre les coffres et fouille les galeries pour trouver ton premier objet.", "Open chests and explore the mines to find your first item.")
    };
    private void GearView(Paint g, float x, float y, float width)
    {
        g.Box(x, y, width, 586, true);
        x += 30; width -= 60;
        int vendor = Vendor(counterTab);
        g.Head(vendor < 0 ? T("Équipement", "Equipment") : book.People[vendor].Name + "   ·   " + L(book.People[vendor]), x, y + 21, Gold, width * .63f, 1.27f);
        g.Pic("items/hud3", x + width - 230, y + 21, 30, 30);
        g.Label(Game.Link.Rupees + T(" pièces", " coins"), x + width - 193, y + 24, Gold, max: 168);
        for (int i = 0; i < 6; i++)
        {
            float w = width / 6, left = x + w * i; bool active = (int)counterTab == i;
            g.Fill(left, y + 75, w - 3, 45, active ? Bronze : Slate);
            g.Hint(ServiceName((Service)i), left + w * .5f, y + 88, active ? Gold : Cream, w - 15, true);
        }
        var list = Stock();
        int count = list.Count;
        float split = width * .49f, right = x + split + 22, w2 = width - split - 23;
        g.Fill(x + split, y + 140, 1, 325, Bronze);
        if (count == 0)
        {
            g.Pic(vendor >= 0 ? "portraits/" + vendor : "system/portrait", x + split / 2 - 82, y + 159, 164, 164);
            g.Body(EmptyStock(), x + 16, y + 344, split - 50, Cream);
        }
        else
        {
            int start = Math.Clamp(cursor - 3, 0, Math.Max(0, count - 7));
            for (int i = start; i < Math.Min(count, start + 7); i++)
            {
                var row = list[i];
                float top = y + 135 + (i - start) * 46;
                bool selected = i == cursor;
                if (selected) { g.Fill(x, top, split - 23, 45, Bronze * .52f); g.Edge(x, top, split - 23, 45, Trim); }
                g.Pic("items/gear" + (Unknown(row) ? 5 : row.Icon), x + 7, top + 4, 36, 36);
                var col = Unknown(row) ? Mist : Grades[row.Grade];
                g.Label(GearName(row), x + 52, top + 11, col, zoom: .9f, max: split - 172);
                string badge = Where(row) switch
                {
                    Place.Resale => T("Rachat", "Rebuy"),
                    Place.Vault or Place.Sealed => T("Coffre", "Vault"),
                    Place.Worn => T("Porté", "Worn"),
                    _ => counterTab == Service.Market ? row.Price + T(" or", " gold") : Polish(row) > 0 ? "+" + Polish(row) : ""
                };
                g.Hint(badge, x + split - 69, top + 13, Aqua, 83, true);
            }
            if (count > 7)
            {
                g.Fill(x + split - 15, y + 135, 4, 318, Slate);
                g.Fill(x + split - 15, y + 135 + 318f * start / count, 4, 318f * 7 / count, Gold);
            }
        }
        for (int j = 0; j < 5; j++)
        {
            float xx = right + w2 * j / 5;
            var piece = worn[j];
            g.Tile(xx + 6, y + 143, 59, piece != null);
            g.Pic("items/gear" + (piece?.Icon ?? j), xx + 9, y + 146, 53, 53, piece != null ? 1 : .27f);
            if (piece != null) g.Hint("+" + Value(piece), xx + 59, y + 186, Aqua, 28, true);
        }
        if (cursor < count)
        {
            var item = list[cursor];
            bool sealedItem = Unknown(item);
            Color hue = sealedItem ? Mist : Grades[item.Grade];
            g.Head(GearName(item), right, y + 223, hue, w2, 1.07f);
            g.Hint(Quality(item) + "   ·   " + Origin(item), right, y + 262, Mist, w2);
            if (sealedItem)
                g.Body(T("Le sceau d’Aubin révèle la nature de cette pièce.", "Aubin can reveal the item hidden beneath this seal."), right, y + 298, w2, Cream, .96f);
            else
            {
                g.Label(Gain(item.Kind, Value(item)), right, y + 301, Cream, max: w2);
                g.Hint(Category(item.Kind) + T("   ·   Bonus actuel   +", "   ·   Equipped   +") + Power(item.Kind) + T("      Améliorations   ", "      Upgrades   ") + Polish(item) + " / 2", right, y + 341, Aqua, w2);
                if (counterTab == Service.Polish && Polish(item) < 2) g.Hint(Gain(item.Kind, Value(item) + 1), right, y + 370, Gold, w2);
            }
            int cost = Cost(item);
            var refusal = Refusal(item);
            if (refusal != null) g.Label(refusal, right, y + 422, Mist, max: w2);
            else
            {
                string action = confirming ? T("Confirmer", "Confirm") : ActionName(item);
                string money = cost == 0 ? "" : "   ·   " + (cost < 0 ? "+" : "") + Math.Abs(cost) + T(" pièces", " coins");
                g.Fill(right, y + 406, w2, 52, confirming ? Bronze : Slate);
                g.Key("X", right + 10, y + 420);
                g.Label(action + money, right + 55, y + 419, Gold, max: w2 - 69);
            }
        }
        else g.Body(T("Trouve les pièces dans les coffres ou sur tes adversaires. Les échos des quatre secteurs cachent leurs propres trésors.",
            "Find gear in chests and on enemies. The echoes in each of the four sectors hide treasures too."), right, y + 235, w2, Cream, .95f);
        string info = frame < receiptUntil && receipt != null ? receipt :
            counterTab == Service.Sell ? T("Seule la dernière vente peut être rachetée.", "Only your latest sale can be bought back.") :
            counterTab == Service.Outfit ? T("Aubin identifie les trouvailles. Éloi améliore et rachète les pièces.", "Aubin identifies finds. Éloi upgrades and buys gear.") :
            vendor >= 0 && ReadyAtShop ? T("Sélectionne une pièce. Z annule une confirmation.", "Choose an item. Z cancels a confirmation.") :
            vendor >= 0 ? T("Approche-toi de ", "Stand near ") + book.People[vendor].Name + T(" pour utiliser ce service.", " to use this service.") : "";
        g.Hint(info, x, y + 482, Aqua, width - 92);
        if (count > 0) g.Hint($"{cursor + 1} / {count}", x + width - 41, y + 482, Mist, 75, true);
        g.Fill(x, y + 516, width, 1, Bronze);
        g.Hint(T("Haut / Bas    Choisir        Gauche / Droite    Service        X    Valider        Z    Retour",
            "Up / Down    Select        Left / Right    Service        X    Confirm        Z    Back"), x + width / 2, y + 536, Cream, width, true);
    }
}
