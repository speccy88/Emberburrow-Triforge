namespace Emberburrow;
public sealed partial class Valbois
{
    private void Help(Paint g, float x, float y, float w)
    {
        g.Box(x, y, w, 586, true);
        string[] chapters = [T("Premiers pas", "First steps"), T("Miroir et exploration", "Mirror and exploration"), T("Combat et équipement", "Combat and gear")];
        string[] icons = ["system/portrait", "items/mirror-76", "items/blade4"];
        g.Pic(icons[cursor], x + 26, y + 13, 56, 56);
        g.Head(chapters[cursor], x + 95, y + 25, Gold, w - 310, 1.25f);
        g.Hint(T("Aide   ", "Help   ") + (cursor + 1) + " / 3", x + w - 146, y + 31, Mist, 120);
        g.Fill(x + 22, y + 81, w - 44, 1, Bronze);
        (string key, string detail)[] notes = cursor switch
        {
            0 => [
                (T("Flèches","Arrows"),T("Marcher et choisir","Move and navigate")),
                ("X",T("Parler, lire, activer, accepter","Talk, read, activate, accept")),
                ("Z",T("Attaquer, refuser, fermer","Attack, decline, close")),
                (T("Entrée","Enter"),T("Objets et talents","Items and skills")),
                ("L",T("Passer en anglais","Switch to French")),
                ("Ctrl + Q",T("Sauver et revenir aux fichiers","Save and return to files")),
                (T("Maj + F1","Shift + F1"),T("Sauvegarde rapide","Save a quick state")),
                ("F1",T("Recharger la sauvegarde rapide","Load a quick state"))],
            1 => [
                ("D",T("Changer de rive sur place","Change world in place")),
                ("S",T("Ouvrir la carte locale","Open the local map")),
                (T("S  ·  D","S  ·  D"),T("Comparer les deux rives","Compare both shores")),
                (T("S  ·  Entrée","S  ·  Enter"),T("Voir l’atlas des 60 cartes","Open the 60-map atlas")),
                ("J",T("Missions et journal de Lio","Quests and Lio’s journal")),
                (T("J  ·  Gauche","J  ·  Left"),T("Lire l’indice de ce lieu","Read the local hint")),
                ("V",T("Passer à l’objet suivant","Cycle through items")),
                ("A",T("Utiliser l’objet équipé","Use equipped item"))],
            _ => [
                ("Z",T("Relâcher au flash pour la vrille","Hold until the flash, release to spin")),
                ("X",T("Dans le sac, équiper un objet","Equip an item in the bag")),
                ("A",T("Tirer dans la direction du regard","Shoot in the facing direction")),
                ("E",T("Enfiler une pièce d’équipement","Wear a piece of equipment")),
                (T("Gauche","Left"),T("Dans le sac, choisir un talent","Select a skill in the bag")),
                ("X",T("Dépenser un point de talent","Spend one skill point")),
                ("E",T("Près des artisans, commercer","Trade near artisans")),
                ("Z",T("Sortir du comptoir","Leave the counter"))]
        };
        float cw = (w - 64) / 2;
        for (int i = 0; i < notes.Length; i++)
        {
            int row = i % 4;
            float xx = x + 27 + (i / 4) * (cw + 10), yy = y + 102 + row * 70;
            g.Fill(xx, yy, cw, 59, Slate);
            g.Key(notes[i].key, xx + 12, yy + 17, 111);
            g.Hint(notes[i].detail, xx + 139, yy + 19, Cream, cw - 150);
        }
        string tip = cursor switch
        {
            0 => T("Parle à Léon au centre de Valbois. Sur Mac, ajoute Fn si les touches F1 à F4 pilotent le système. Le choix du fichier remet ton chaton sur la place.",
                "Meet Léon in the center of Valbois. On Mac, hold Fn as well if the function keys control the system. Opening a regular save brings you back to the square."),
            1 => T("Un miroir sombre signale un obstacle. Dans un refuge, presse D sur une dalle pour y laisser ton reflet. Marche sur l’autre dalle du même motif avant de retraverser.",
                "A dim mirror means the landing is blocked. At a refuge, press D on a tile to leave your reflection there. Walk to its matching tile before crossing again."),
            _ => T("Tourne le bouclier vers les projectiles sans frapper. Sors des cercles au sol. Un tir de givre brise la garde et interrompt une attaque.",
                "Face shots with your shield while resting your blade. Step outside circles on the floor. A frost shot breaks guard and interrupts attacks.")
        };
        g.Body(tip, x + 34, y + 401, w - 71, Cream, .97f);
        g.Fill(x + 22, y + 523, w - 44, 1, Bronze);
        g.Hint(T("Gauche / Droite   Page       H ou Z   Fermer       L   Français / English", "Left / Right   Page       H or Z   Close       L   Français / English"), x + w / 2, y + 540, Gold, w - 52, true);
    }
}
