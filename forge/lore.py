"""Bilingual catalogue based on Emberburrow's data, Valbois stories and shop commissions."""
NAMES=['Aubin','Éloi','Rosalie','Maëlle','Basile','Corentin','Prunelle','Aline','Léon','Ninon','Raoul','Blanche','Lio']
ROLES=[('Archiviste','Archivist'),('Forgeron','Smith'),('Herboriste','Herbalist'),('Magicienne','Mage'),('Aubergiste','Innkeeper'),('Conteur','Storyteller'),('Marchande','Trader'),('Jardinière','Gardener'),('Chef de la mine','Mine foreman'),('Dépositaire','Storekeeper'),('Veilleur','Watchman'),('Bergère','Shepherd'),('Apprenti horloger','Clockmaker’s apprentice')]
LOCALS={0:(14,19),1:(33,11),2:(7,29),3:(33,29),4:(7,11),5:(30,21),6:(10,20),7:(10,25),8:(20,21),9:(29,11),11:(26,29)}
BIOMES=['Valbois','Galeries de bois','Aqueducs','Cavernes de cristal','Fonderie profonde']
AREAS=['Valbois','Timber Tunnels','Aqueducts','Crystal Caves','Deep Foundry']
LAMPS=[('Cuivre','Copper'),('Source','Spring'),('Quartz','Quartz'),('Creuset','Crucible')]
FOES=[
 ('Galet moussu','Moss Pebble',0),('Souriceau guetteur','Mouse Sentry',1),('Pioche à ressort','Spring Pick',2),('Arbalétrier à clé','Clockwork Archer',5),
 ('Aile de quartz','Quartz Wing',9),('Crapaud cornu','Horned Toad',11),('Carapace roulante','Rolling Shell',17),('Bélier lancier','Ram Lancer',8),
 ('Archer des cimes','Peak Archer',10),('Souffleur de spores','Spore Blower',14),('Félin de pierre','Stone Cat',7),('Gecko de braise','Ember Gecko',16),
 ('Couleuvre en cotte','Chainmail Snake',23),('Fée du prisme','Prism Fairy',26),('Armure animée','Living Armor',24),('Illusionniste','Illusionist',27),
 ('Le Fracasseur','The Crusher',13),('Le Roi à ressort','The Clockwork King',12),('Le Gardien du treuil','The Winch Keeper',21),('La Reine des vannes','The Sluice Queen',22),
 ('La Reine des spores','The Spore Queen',18),('Le Tailleur de géodes','The Geode Cutter',31),('Le Colosse de quartz','The Quartz Colossus',28),
 ('La Salamandre cuirassée','The Armored Salamander',16),('Le Grand Arpenteur','The Grand Surveyor',30),('Le Dragon du creuset','The Crucible Dragon',29)]
POOLS=[(0,1,2),(0,1,2,3),(1,2,3,4,5),(2,3,7,4),(2,5,7,8,10),(7,9,8,10),(5,6,7,9),(6,9,10,11),(4,6,9,11),(6,9,10,11),(10,11,12),(11,12,13,14),(11,12,14,15),(9,12,13,14,15),(12,13,14,15),(12,13,14,15)]
# Item, translation, recipient, sprite, location, task, narration, reward.
RELICS={
 2:('Filtre de la source','Spring filter',2,('mineProps',10),(7,7),'L’eau du puits','Water in the well',
 'L’eau du puits a un drôle de goût. Retrouve le filtre de la pompe au nord-ouest du deuxième étage.',
 'The well water tastes strange. Find the pump filter in the northwest corner of floor 2.',
 'Trois potions de vie','Three health potions'),
 4:('Enseigne de l’auberge','Inn sign',4,('mineProps',9),(31,7),'L’enseigne disparue','The missing sign',
 'Cabri a encore agrandi sa collection. Mon enseigne est au fond de la galerie nord-est de l’étage 4.',
 'Cabri added to his collection again. My sign is at the end of the northeast tunnel on floor 4.',
 '75 pièces d’or','75 gold coins'),
 5:('Minerai étoilé','Star ore',1,('mineGear',8),(31,25),'Le filon étoilé','The star vein',
 'Le filon de l’étage 5 laisse une poudre d’argent sur le cuir. Rapporte-moi un éclat de la galerie sud-est.',
 'The vein on floor 5 leaves silver dust on leather. Bring me a shard from the southeast tunnel.',
 'Cotte de l’écluse','Sluice Mail'),
 6:('Registre des écluses','Sluice logbook',0,('loot',9),(7,7),'Le registre des écluses','The sluice logbook',
 'Les équipes de nuit signaient un registre près des pompes. Il est resté au nord-ouest de l’étage 6.',
 'The night crews signed a book by the pumps. It’s still in the northwest corner of floor 6.',
 'Récupération de mana accrue','Faster mana recovery'),
 7:('Clé du canal','Canal key',5,('charms',3),(31,7),'Le canal condamné','The sealed canal',
 'À l’étage 7, tire le frein à l’est et récupère ma clé dans la pièce au nord du frein.',
 'On floor 7, release the eastern brake. I left my key in the room just north of it.',
 '60 pièces et deux potions de mana','60 coins and two mana potions'),
 9:('Morille bleue','Blue morel',2,('loot',11),(31,7),'La morille bleue','The blue morel',
 'Une morille bleue pousse au nord-est de l’étage 9. Apporte-la à Rosalie, elle en fera un fortifiant.',
 'A blue morel grows in the northeast of floor 9. Take it to Rosalie for a tonic.',
 'Un cœur supplémentaire','One extra heart'),
 10:('Enclume du fondeur','Smelter’s anvil',1,('loot',15),(7,7),'L’enclume du fondeur','The smelter’s anvil',
 'La première enclume de Valbois est dans l’atelier nord-ouest de l’étage 10. J’ai encore le moule du pic de mon père.',
 'The first anvil of Valbois is in the northwest workshop on floor 10. I still have the mold for my father’s pick.',
 'Pic du fondeur · minerai doublé','Smelter’s pick · double ore'),
 15:('Fiole du veilleur','Watchman’s vial',10,('loot',2),(31,7),'La ronde du veilleur','The watchman’s rounds',
 'Ma lampe s’éteint. Une fiole de l’étage 15, au nord-est, me permettrait de rentrer. Je t’attends à l’étage 14.',
 'My lamp is fading. A vial from the northeast of floor 15 could get me home. I’ll wait on floor 14.',
 'Anneau du veilleur · un cœur','Watchman’s ring · one heart')}
PRIZES={2:('Maillet du Fracasseur','Crusher’s hammer'),3:('Couronne des rouages','Clockwork crown'),4:('Arc du treuil','Winch bow'),6:('Anneau de la source','Spring ring'),8:('Bâton des profondeurs','Deep staff'),10:('Pic de cristal','Crystal pick'),12:('Plastron de quartz','Quartz breastplate'),13:('Cape de la fonderie','Foundry cape'),15:('Bâton du conseil','Council staff'),16:('Épée du creuset','Crucible sword')}
STORIES=[
 ('Lio connaissait le secret du Roi à ressort. Après un coup, ses rouages se figent. C’est le moment de riposter.',
  'Lio knew the Clockwork King’s secret. His gears lock after a strike. That’s your chance to hit back.'),
 ('Le Fracasseur bat la mesure sur les rails. Les wagonnets de farine sont coincés au deuxième étage. Tu préviendras Basile ?',
  'The Crusher beats time on the rails. The flour carts are stuck on floor 2. Let Basile know when they’re free.'),
 ('Lio a tracé une flèche sur le contrepoids. On la remarque mieux quand la lampe du treuil s’allume.',
  'Lio scratched an arrow on the counterweight. It shows up when the winch lamp burns bright.'),
 ('Un soir, le vieux treuil a remonté un panier plein de chatons endormis. La mine, elle, ne dort jamais.',
  'The old winch once brought up a basket of sleeping kittens. The mine itself never sleeps.'),
 ('Sous les écluses, on entend encore les cloches des équipes de nuit. Elles tintent deux fois quand la voie est libre.',
  'You can still hear the night crew’s bells beneath the gates. Two chimes mean the track is clear.'),
 ('Le registre de la pompe est ouvert à la dernière page. Lio a signé de sa patte, à côté du nom de son père.',
  'The pump log lies open on its last page. Lio signed with a pawprint next to his father’s name.'),
 ('La clé du canal a glissé au fond de la grille. Le frein de droite soulève la grille et arrête la roue.',
  'The canal key slipped beneath the grate. The right brake raises it and stops the wheel.'),
 ('Les spores bleues font éternuer les mineurs. La reine, elle, souffle si fort que les lampes s’éteignent.',
  'Blue spores make the miners sneeze. Their queen can blow hard enough to put out a lamp.'),
 ('Lio a dessiné les champignons à l’encre violette. Une seule morille est peinte en bleu.',
  'Lio drew the mushrooms in violet ink. Just one morel is painted blue.'),
 ('On raconte que le premier pic d’Éloi chantait en touchant le quartz. Il n’en reste que le moule.',
  'They say Éloi’s first pick sang when it touched quartz. Only the mold remains.'),
 ('Sur la glace, garde tes pattes en mouvement. Les grandes dalles bleues te feront glisser.',
  'Keep your paws moving on the ice. The big blue tiles are slippery.'),
 ('Le colosse ne garde pas un trésor. Il veille sur les noms gravés dans le cristal. Celui de Lio est tout en bas.',
  'The colossus guards the names carved into the crystal. Lio’s name is at the very bottom.'),
 ('Derrière la cuirasse de la salamandre se cache le dernier chemin vers les fourneaux.',
  'The last path to the furnaces lies behind the salamander’s armor.'),
 ('Quand le métal rouge affleure entre les dalles, passe à côté. Tes coussinets te remercieront.',
  'When hot metal shines between the stones, step around it. Your paw pads will thank you.'),
 ('Le Grand Arpenteur a scellé le conseil. Un trait de craie court de la galerie ouest à sa porte.',
  'The Grand Surveyor sealed the council chamber. A chalk mark runs from the west tunnel to his door.'),
 ('« Je suis rentré par le vieux puits. Je laisse la lampe à ceux qui suivront. » Une petite patte signe la lettre de Lio.',
  '“I made it home through the old shaft. I’ll leave my lamp for whoever follows.” A tiny pawprint signs Lio’s letter.')]
