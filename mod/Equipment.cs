namespace Emberburrow;

public sealed partial class Valbois
{
    // Each find has a permanent event-book variable. The tens digit counts polishes.
    // Hidden gear stays hidden in the vault. Only the most recent sale can be bought back.
    private enum Place { Missing, Wrapped, Bag, Worn, Vault, Resale, Sold, Sealed }
    private enum Service { Outfit, Study, Market, Polish, Sell, Store }
    private Service counterTab;
    private bool confirming;
    private string receipt;
    private int receiptUntil;
    private readonly Gear[] worn = new Gear[5];
    private static Place Where(Gear gear) => (Place)(V(gear.Variable) % 10);
    private static int Polish(Gear gear) => V(gear.Variable) / 10;
    private static int Value(Gear gear) => gear == null ? 0 : gear.Bonus + Polish(gear);
    private int Power(int kind) => Value(worn[kind]);
    private static bool Unknown(Gear gear) => Where(gear) is Place.Wrapped or Place.Sealed;
    private static bool Stored(Gear gear) => Where(gear) is Place.Vault or Place.Sealed;
    private static void Put(Gear gear, Place place, int increment = 0) =>
        Set(gear.Variable, 10 * (Polish(gear) + increment) + (int)place);
    private void CheckOutfit()
    {
        Array.Clear(worn);
        foreach (var gear in book.Gear)
            if (Where(gear) == Place.Worn) worn[gear.Kind] = gear;
    }
    private int Vendor(Service service) => service switch
    {
        Service.Study => 0,
        Service.Polish or Service.Sell => 1,
        Service.Market => 6,
        Service.Store => 9,
        _ => -1
    };
    private static Service AtCounter(int id) => id switch
    {
        0 => Service.Study,
        1 => Service.Polish,
        6 => Service.Market,
        9 => Service.Store,
        _ => Service.Outfit
    };
    private int Nearby()
    {
        if (area == null || Shadow || floor != 0) return -1;
        foreach (var obj in area.Objects)
            if (obj.Kind == "npc" && Range(FeetX - obj.X * 16 - 8, FeetY - obj.Y * 16 - 8) <= 33) return obj.Index;
        return -1;
    }
    private bool ReadyAtShop => counterTab == Service.Outfit || Nearby() == Vendor(counterTab);
    private List<Gear> Stock()
    {
        int depth = V(4);
        return book.Gear.Where(g => counterTab switch
        {
            Service.Outfit => Where(g) is Place.Bag or Place.Worn or Place.Wrapped,
            Service.Study => Where(g) == Place.Wrapped,
            Service.Market => g.Origin == "shop" && Where(g) == Place.Missing && depth >= g.Depth,
            Service.Polish => Where(g) is Place.Bag or Place.Worn,
            Service.Sell => Where(g) is Place.Bag or Place.Resale,
            Service.Store => Where(g) is Place.Bag or Place.Wrapped or Place.Sealed or Place.Vault,
            _ => false
        }).OrderByDescending(g => Stored(g) || Where(g) == Place.Resale).ThenBy(g => g.Index).ToList();
    }
    private int Cost(Gear gear) => counterTab switch
    {
        Service.Study => 6 + gear.Grade * 2,
        Service.Market => gear.Price,
        Service.Polish => 24 + 16 * Polish(gear),
        Service.Sell => (Where(gear) == Place.Resale ? 1 : -1) * (gear.Price * 2 / 5 + Polish(gear) * 6),
        _ => 0
    };
    private string GearName(Gear gear) => Unknown(gear) ? T("Objet à identifier", "Unidentified find") : L(gear);
    private string Category(int j) => j switch
    {
        0 => T("Lame", "Blade"),
        1 => T("Cotte", "Mail"),
        2 => T("Anneau", "Ring"),
        3 => T("Arc", "Bow"),
        _ => T("Bâton", "Staff")
    };
    private string Gain(int j, int power) => j switch
    {
        0 => T($"+{power} aux attaques de mêlée", $"+{power} melee damage"),
        1 => T($"Réduit les dégâts magiques de {power}", $"Reduces spell damage by {power}"),
        2 => T($"Régénération de mana   +{power}", $"Mana recovery   +{power}"),
        3 => T($"+{power} aux dégâts des flèches", $"+{power} arrow damage"),
        _ => T($"+{power} aux dégâts des sorts", $"+{power} spell damage")
    };
    private string ServiceName(Service s) => s switch
    {
        Service.Outfit => T("Équipement", "Gear"),
        Service.Study => T("Identifier", "Identify"),
        Service.Market => T("Acheter", "Buy"),
        Service.Polish => T("Améliorer", "Upgrade"),
        Service.Sell => T("Vendre", "Sell"),
        _ => T("Coffre", "Vault")
    };
    private string ActionName(Gear gear) => counterTab switch
    {
        Service.Outfit => Where(gear) == Place.Worn ? T("Retirer", "Unequip") : T("Équiper", "Equip"),
        Service.Store => Stored(gear) ? T("Retirer du coffre", "Retrieve") : T("Déposer", "Deposit"),
        Service.Sell when Where(gear) == Place.Resale => T("Racheter", "Repurchase"),
        _ => ServiceName(counterTab)
    };
    private string Refusal(Gear gear)
    {
        if (!ReadyAtShop) return T("Va voir ", "Visit ") + book.People[Vendor(counterTab)].Name + T(" à Valbois.", " in Valbois.");
        if (counterTab == Service.Outfit && Unknown(gear)) return T("Aubin peut identifier cet objet.", "Aubin can identify this item.");
        if (counterTab == Service.Polish && Polish(gear) >= 2) return T("Les deux améliorations sont faites.", "Both upgrades are complete.");
        if (Cost(gear) > Game.Link.Rupees) return T("Il manque ", "You need ") + (Cost(gear) - Game.Link.Rupees) + T(" pièces.", " more coins.");
        return null;
    }
    private void UpdateStock(string message)
    {
        confirming = false;
        receipt = message;
        receiptUntil = frame + 160;
    }
    private void GearButton(Buttons keys)
    {
        bool has(Buttons b) => (keys & b) != 0;
        if (keys == Buttons.None) return;
        if (has(Buttons.B) && confirming) { UpdateStock(null); return; }
        if (has(Buttons.Start | Buttons.B | Buttons.Select | Buttons.X | Buttons.L | Buttons.Y))
        { panel = Panel.None; Play("tap", .2f); return; }
        if (has(Buttons.Left | Buttons.Right))
        {
            counterTab = (Service)(((int)counterTab + (has(Buttons.Left) ? 5 : 1)) % 6);
            cursor = 0; UpdateStock(null); Play("tap", .2f); return;
        }
        var list = Stock();
        int count = list.Count;
        if (count == 0) return;
        if (has(Buttons.Up | Buttons.Down))
        {
            cursor = (cursor + (has(Buttons.Up) ? count - 1 : 1)) % count;
            UpdateStock(null); Play("tap", .2f); return;
        }
        if (!has(Buttons.A) || cursor >= count) return;
        var g = list[cursor];
        if (Refusal(g) != null) { Play("parry", .22f); return; }
        int cost = Cost(g);
        if (cost != 0 && !confirming) { confirming = true; receipt = null; Play("tap"); return; }
        string action = ActionName(g);
        switch (counterTab)
        {
            case Service.Outfit:
                if (Where(g) == Place.Worn) Put(g, Place.Bag);
                else
                {
                    var old = worn[g.Kind];
                    if (old != null) Put(old, Place.Bag);
                    Put(g, Place.Worn);
                }
                break;
            case Service.Study:
            case Service.Market: Put(g, Place.Bag); break;
            case Service.Polish: Put(g, Where(g), 1); break;
            case Service.Sell:
                if (Where(g) == Place.Resale) Put(g, Place.Bag);
                else
                {
                    foreach (var item in book.Gear)
                        if (Where(item) == Place.Resale) Put(item, Place.Sold);
                    Put(g, Place.Resale);
                }
                break;
            case Service.Store:
                Put(g, Where(g) switch { Place.Vault => Place.Bag, Place.Sealed => Place.Wrapped, Place.Wrapped => Place.Sealed, _ => Place.Vault });
                break;
        }
        Game.Link.Rupees -= cost;
        CheckOutfit();
        cursor = Math.Max(0, Stock().IndexOf(g));
        Log($"Gear {counterTab} · {g.Index} · {Where(g)} · +{Polish(g)} · {cost} · {Game.Link.Rupees} · frame {frame}");
        UpdateStock(action + "  ·  " + GearName(g));
        Play(counterTab == Service.Polish ? "cristal" : cost != 0 ? "coin" : "cloth");
    }
    private void Found(Gear gear)
    {
        if (Where(gear) != Place.Missing) return;
        Put(gear, gear.Hidden ? Place.Wrapped : Place.Bag);
        Alert(GearName(gear) + T("   ·   E   Équipement", "   ·   E   Gear"), 175);
        Log($"Found {gear.Origin} · {gear.Index} · {Where(gear)} · frame {frame}");
        Play("gem", .37f);
    }
}
