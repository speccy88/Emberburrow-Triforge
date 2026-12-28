// This file is included by Playtest=true only. Exercise the real UI with joypad taps.
namespace Emberburrow;

public sealed partial class Valbois
{
    private int purchase, visit, lives = -1, tonics, bank;
    private bool withdraw;
    private readonly (Service service, int item, int expected)[] purchases = [
        (Service.Study,1,2), (Service.Outfit,0,3), (Service.Outfit,1,3),
        (Service.Store,2,4), (Service.Store,4,7), (Service.Store,4,1),
        (Service.Polish,0,13), (Service.Polish,0,23),
        (Service.Sell,5,5), (Service.Sell,5,2),
        (Service.Sell,3,5), (Service.Sell,5,5),
        (Service.Market,32,2), (Service.Outfit,32,3)
    ];
    private Buttons Shopping()
    {
        if (V(2) > 0) return Tap(Buttons.A, 15);
        if (lives < 0)
        {
            lives = V(6); tonics = V(7); bank = V(12);
            withdraw = bank >= 30;
        }
        if (visit < 4)
        {
            if (visit == 0 && V(6) > lives || visit == 1 && V(7) > tonics ||
                visit == 2 && V(12) == bank + (withdraw ? -30 : 30) || visit == 3 && Game.Items[Equipment.Shield].Level > 0)
            {
                Log($"Visit {visit} · {padFrame} · rupees {Game.Link.Rupees} · potions {V(6)}/{V(7)} · arrows {V(13)} · shield {Game.Items[Equipment.Shield].Level}");
                visit++;
                return Buttons.None;
            }
            return Use(new[] { 3, 4, 10, 7 }[visit]);
        }
        if (purchase == purchases.Length)
        {
            if (panel != Panel.None) return Tap(Buttons.B);
            Log($"CHECK {padFrame} · worn {Power(0)}/{Power(1)} · gold {Game.Link.Rupees} · V12 {V(12)} · shield {Game.Items[Equipment.Shield].Level}");
            stopped = padFrame;
            return Buttons.None;
        }
        var (service, item, expected) = purchases[purchase];
        if (V(32 + item) == expected) { purchase++; return Buttons.None; }
        int person = Vendor(service);
        if (person >= 0 && Nearby() != person)
        {
            if (panel != Panel.None) return Tap(Buttons.B);
            return Use(person + 1);
        }
        if (panel == Panel.None) return Tap(Buttons.L);
        if (panel != Panel.Gear) return Tap(Buttons.B);
        if (counterTab != service) return Tap(Buttons.Right);
        if (Stock().Count > cursor && Stock()[cursor].Index == item) return Tap(Buttons.A, 14);
        return Tap(Buttons.Down);
    }
}
