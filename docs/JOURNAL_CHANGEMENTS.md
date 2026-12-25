# Journal des changements du site (marathon 23-25/12/2026)

## 23/12/2026 soir (session Claude, marathon GTA VI France)
- Soluce : les 46 missions sans pas-à-pas sont rédigées (chapitres 3, 4, 5) : 151/151 missions ont leur soluce. Source par mission : page PowerPyx de la mission (champ "src" dans data/soluce/gta6.json), contrôlée par un second agent qui a retiré les détails non soutenus.
- Bible : 46 fiches (16 avant). Nouvelles rubriques "jeu", "vehicule", "arme" (tools/pub.py _RUBS, clés bb_rub_*). 30 nouvelles fiches (véhicules, armes, argent, braquages, collection, activités, téléphone, planques, police, Étrangers et Freaks, radios, 5 personnages) et 14 fiches persos/lieux réécrites avec les faits d'après la sortie (doubleurs, rôle, lieux). Image : fichier de assets/img/rockstar/ ou chemin complet d'une image d'article (_bb_img).
- Journal : relecture des 1560 articles FR. 99 fautes corrigées, 41 incohérences internes corrigées (décomptes de jours, préchargement du 10/11, sources mal attribuées), 3 liens morts réparés. Corrections faites en français seulement : les traductions ne sont pas retouchées.
- Accueil : titre et description d'après la sortie (fini « compte à rebours avant le 19 novembre »), h1 « GTA 6 : actualité, soluce et guides en français ».
- IndexNow : 1887 URL envoyées (bible, missions, 17 langues).
- Laissé tel quel : 309 descriptions de plus de 170 caractères et 168 titres de plus de 80 caractères (coupés par Google, sans gravité) ; incohérences qui demandent une vérification externe (Poynter, Kotaku, Ultimate physique…).
- Objets de collection (data/carte.json) : +141 points sans coordonnées (108 WAiNK, 18 séries de cartes, 6 sites de courses, 9 activités) et notes de couches corrigées (méditation : 9 lieux × 2 personnages ; courses : 20 victoires sur 40 courses ; zones : dévoiler toute la carte, pas de liste de 52 zones publiée).

## 24/12/2026 matin (session Claude, vague 3 : soluces à deux sources)
- Correctif : les 46 missions rédigées le 23/12 avaient leurs liens dans un champ "src" que la page ne lit pas (ligne « Sources : » vide). Liens déplacés dans w.sources, champ "src" supprimé.
- Seconde source : chaque mission (151/151) a maintenant une page de soluce d'un autre site que PowerPyx et GTABase (VGC, Game8, TheClick, games.gg, gta.guide, GTABoom, KeenGamer…), ajoutée à w.sources. 88 concordent, 63 concordent en partie.
- Arbitrage : les 28 écarts ont été tranchés avec une 3e source. 19 étapes corrigées (fusion ou correction confirmée par au moins 2 sources), 9 gardées telles quelles ; les 19 étapes sont retraduites dans les 15 autres langues (clés mw_* retirées puis traduire_i18n.py).

## 24/12/2026 matin (vague 4 : traductions du journal)
- Les 41 corrections de faits faites en français le 23/12 (décomptes de jours, préchargement du 10/11, sources mal attribuées…) sont reportées dans les 16 traductions : 594 pages <langue>/journal/<id>.html corrigées (656 passages), plus l'article Vintage Vice City dans data/articles.json. 14 traductions étaient déjà justes ; 48 passages introuvables ou hors du paragraphe visé, laissés tels quels.
- Méthode : paragraphe aligné sur le français, passage exact rendu par un agent, remplacé seulement dans ce paragraphe et dans les reprises de la même phrase (description, données structurées), jamais ailleurs dans la page.
- Les 22 incohérences non corrigées en français (vérification externe nécessaire) ne sont pas reportées.

## 24/12/2026 (vague 5 : Bible 46 → 81 fiches)
- 35 fiches ajoutées, rédigées puis vérifiées source par source (spoilers retirés : trahisons, morts, fin), puis relues pour le style :
  - personnages (18) : Andrea, Giorgio Gallo, Valentina, Gustavo Herrera, Andrés de León, Aldo Méndez, Yasmani Cabrera, Abe Gonzalez, Vicki, Yago, Karim, Nate Bozer, Kyle McKittrick, Donnie, Shirley, Billy (Thrillbilly Mud Club), Wyman, Pilot Pete ;
  - lieux (7) : Ocean Beach, Hamlet, Key Lento, Stockyard, aéroport VCIA, La Perle, Little Cuba ;
  - jeu (10) : trophées, animaux/chasse/pêche, santé et compétences, mises à jour, état de GTA Online, boutiques de vêtements, coiffeurs et tatoueurs, Pay'n'Spray et tuning, restaurants et supérettes, banques/BuckMe/distributeurs.
- Images : aucune fiche de personnage n'utilise le portrait d'un autre personnage ; décor Rockstar ou image d'un article lié.
- bb_md (description de la page Bible) élargie aux quartiers, commerces et trophées.

## 24/12/2026 (vague 6 : journal ancien)
- Maillage : les 15 articles de 2022 n'avaient aucun lien interne. Chacun reçoit un « À lire aussi » (format jr-aussi) vers l'article le plus proche par le sujet ou par la date (ex. fuite de septembre 2022 → intrusion confirmée → arrestation → procès de 2023), dans les 17 langues (255 pages), titre repris du h1 de la page cible.
- Incohérences en suspens : les 22 cas laissés le 23/12 faute de vérification externe sont tranchés avec une source lue (Dexerto, GamesRadar, Variety, TechPowerUp, Irish News, Beebom, Poynter…). 17 corrigés en français (préchargement avancé au 10/11 déjà connu au 5-8/11, GTA Online non annoncé, Ultimate en numérique seulement, Charlie Kinloch au masculin, Emberville avant la sortie, deux états de recherche, 74 % PS5…), puis reportés dans les 16 traductions (222 passages, 207 pages ; tournures corrigées à la main en en/pt/id/vi pour Selfridges). 5 gardés tels quels car justes à la date de l'article (Poynter 17 millions, poster à 0,99 $, patch de sortie, enquête Kotaku du 10/12, « plus de 170 espèces »).

## 24/12/2026 (vague 7 : cohérence interne Bible / carte / soluce)
- 4 agents ont comparé entre elles les 81 fiches et les notes de la carte, puis tranché chaque contradiction avec une source lue. 21 passages corrigés (FR + EN, retraduits en 15 langues) :
  - préchargement : 10 novembre en numérique, 12 pour les boîtes (fiches Éditions, Débuter) ; taille du téléchargement connue (212 Go) ;
  - garages : prix affichés (200 000 $ les huit) et prix avec la remise BuckMe Gold de 20 % (160 000 $), fiche, couche et 8 points de la carte ; origine corrigée de 7 garages bonus (fresques 1010, quête de Randy, street arts, secret du chapitre 3, GTA+, précommande, Ultimate) au lieu de « offert par l'histoire » ;
  - nom de mission « That's Where The Money Is… », quartier Balsero, Laird 350 (seul fusil de précision vendu hors magasins étendus), 100 % = 300 cascades sur 397 (250 pour le trophée), 42 médailles d'or de tir, trophée de pêche dès le premier défi, méditation du chapitre 1 non requise, Tourist Trap au chapitre 1, Andrés de León « lié à » Megamundo.
- Fiche Donnie réécrite : il apparaît dans cinq missions du chapitre 1 (Gone Fishing, Clean Up After Donnie, Clear Skies, Don Gone, Donnie's Lost Drugs) ; l'avion de Clear Skies est piloté par Pilot Pete.
- Noms propres : la traduction automatique déformait des noms des nouvelles fiches (« Key Lento » → « Lento clave », « Hamlet » → « Aldea », « Kingfishers » → « martines pescadores », « Pilot Pete » → « piloto Pete »…). tools/traduire.py : 41 noms ajoutés à NOMS, et la protection ne vise plus que des mots entiers, noms les plus longs d'abord (« San Andreas » n'est plus coupé par « Andrea »). Sert aussi à la traduction des articles (routine de Solange) : le comportement ne change que par ces protections en plus. 1097 clés retraduites ; il reste 2 noms déformés en chinois traditionnel.

## 24/12/2026 (vague 8)
- Relecture des 9 articles parus depuis la relecture du 23/12 au soir : aucune faute ni incohérence relevée.
- Bible 81 → 85 fiches : gangs et factions de Leonida (8 gangs + criminels indépendants), opérations de gangs (40 repaires à braquer, trophée Pest Control), Kingfishers, Final Chapter MC. Vérifiées par source, sans spoilers.

## 24/12/2026 (vague 9 : Bible 85 → 97 fiches)
- Lieux (6) : Waxman Island, Watson Bay, Vespucci Island, Crosstown, Rockridge, Salton. Jeu (6) : météo, tempêtes et ouragans ; transports et voyage rapide ; sports et loisirs ; vie nocturne et clubs ; mode photo et Snapmatic ; sauvegarde et rejouabilité des missions. Rédigées puis vérifiées par source ; une étymologie tirée d'un wiki et un exemple de prix retirés.
- tools/traduire.py : 24 noms de lieux de plus figés (Vespucci Island, Wildland Zoo, Leonida Bay, Crosstown…), 301 clés retraduites.

## 24/12/2026 (vague 10 : typographie des traductions)
- Défaut corrigé à la source : la traduction automatique laissait une espace entre un nom figé et la ponctuation qui suit (« GTA 6 , », « Vice City . »). tools/traduire.py, nettoyer() : l'espace est retirée avant , . ; ! ? ) (les deux-points « GTA 6 : » restent, c'est le style maison des titres).
- Corrigé partout dans les 15 langues traduites : 4 676 textes d'interface, Bible et soluce (tools/i18n), 830 champs de data/articles.json, 13 515 pages d'articles (61 817 espaces retirées). Le français et l'anglais, écrits par la rédaction, ne sont pas touchés.

## 24/12/2026 (vague 11 : codes de triche)
- Les 61 codes comparés à PowerPyx et à 5 listes indépendantes (VGC, KeenGamer, The Loadout, GTABoom, OfZen) : 56 confirmés par au moins 2 sources. Corrigés : deux codes cassés par une coquille (« RIGH » dans Raise Wanted Level, « ODWN » dans Maibatsu Sanchez : la flèche ne s'affichait pas), espaces de 4 codes, déblocage du MTL Pumper (découverte dans le menu Progression, au lieu de « inconnu »). Code du Hauners Rhino Tank passé « à confirmer » (PowerPyx et GTABoom divergent). VGC et KeenGamer ajoutés aux sources de la page.

## 24/12/2026 (vague 12 : page guide)
- guide.html (point d'entrée de la soluce, 17 langues) mis à jour après la sortie : tuiles Codes des coffres et Bible ajoutées ; tuile Missions « 151 missions pas à pas, deux sources par mission » ; chaque région et chaque personnage renvoie à sa fiche de la Bible ; nouvelles lignes « Quartiers et lieux » (13 fiches) et « Autres personnages » (18 fiches) ; chronologie : préchargement numérique au 10 novembre (12 pour les boîtes), au lieu du 12.

## 24/12/2026 (vague 13 : soluces partielles)
- Les 26 missions dont la soluce était « partielle » (11) ou « à confirmer » (21) ont été reprises sur deux sources lues chacune (PowerPyx + VGC, Push Square, TheClick, MagicGameWorld, eGamers…) : toutes confirmées et complètes, 23 pas-à-pas allongés (de 1-4 à 3-7 étapes : récompenses, déclencheurs, étapes finales). Retraduites en 15 langues (131 étapes par langue).

## 24/12/2026 (vague 14 : guide des trophées)
- Les 55 trophées ont maintenant une astuce (comment et quand l'obtenir), confirmée par deux guides (PowerPyx, Push Square), affichée sous la description officielle dans les 17 langues (clés tpa_*, champ astuce_fr/astuce_en de data/trophees.json, rendu dans tools/soluce.py, style .tp-ast). Les trophées d'histoire restent sobres et floutés comme avant pour les spoilers.
- Positive Mental Attitude n'est plus marqué « manquable » : les deux guides n'en signalent aucun.

## 24/12/2026 (vague 15 : coffres et récompenses)
- Codes des coffres : les 20 codes publiés confirmés par 3 à 5 guides (KeenGamer, GTABoom, GTABoss, FinalBoss, TheTab). 15 codes ajoutés (35 au total) après contre-vérification par un second agent : repaire du Final Chapter (1982), entrepôts Black Eagle et Leonida Carrier, hôtel Marbelle, planque de Watson Bay, garages de missions (Vamos '74, Raul, Vanessa, maison de fête)… Écartés : 5 codes qui révèlent l'intrigue de fin (bunker du président, site noir IAA, hangar d'une mission tardive), 2 codes qui varient selon la partie, 1 code à source unique. Le chapitre ne s'affiche plus quand il est inconnu ; consigne « tapez tous les chiffres » (codes de 4 à 6 chiffres).
- Récompenses : 41 missions de plus ont leur récompense, confirmée par deux sources (121 sur 151) ; vouvoiement rétabli dans 3 d'entre elles.

## 24/12/2026 (vague 16 : Bible 97 → 106 fiches)
- 9 personnages : Mattia Tauro, Petra et César Navarro, Lorena Caminos, et les figures des séries annexes Kenton Rees, Bret Vogel, Tyrone Russo, Andy Cellerica, Dr Merle. Rédigées, vérifiées par source, puis relues (noms de guides retirés, fait révélateur de fin de partie retiré de la fiche de Mattia). Images : jamais le portrait d'un autre personnage, ni une image déjà prise par une autre fiche (le contrôle de doublons compare maintenant les noms de fichiers).
- tools/traduire.py : 21 noms de plus figés.
- Noms propres, rattrapage : 1 690 textes traduits avant l'ajout des noms figés (916 étapes de soluce, 694 textes de la Bible, quelques textes de trophées, triches et coffres) avaient un nom déformé ou transcrit (« Key Lento », Donnie, Kingfishers, Hamlet…). Retirés puis retraduits avec la protection : les noms restent en caractères latins, comme partout sur le site.
- Même défaut pour la ponctuation chinoise et japonaise (« Shirley 、 Jason ») : nettoyer() retire aussi l'espace avant 、 。 ， ！ ？ ； ） ： ; corrigé dans 425 textes i18n, 73 champs d'articles.json et 4 154 pages d'articles en ja, zh et tw (21 537 espaces).
  Puis les espaces entre une ponctuation CJK et le nom figé suivant (« 、 Jason ») : 1 235 textes i18n, 285 champs d'articles.json, 4 250 pages (le premier essai ratait les noms suivis d'un caractère japonais).

## 24/12/2026 (vague 18 : Bible 106 → 114 fiches)
- Véhicules (4) : motos, tout-terrain et variantes All-Terrain, voitures classiques et muscle cars, vélos. Armes (4) : armes de mêlée, fusils de précision, armes de poing, lanceurs et grenades. Modèles, prix et lieux vérifiés sur deux sources ; relecture de style (plus de références aux listes sources). 30 noms de modèles figés pour la traduction.

## 24/12/2026 (vague 19 : fiches guide)
- Bible 114 → 116 : « Manquables par chapitre » (5 points de non-retour, ce qu'il faut finir à chaque chapitre, sauvegardes manuelles) et « Feuille de route du 100 % et du platine ». Vérifiées sur deux sources ; alignées sur la correction du matin (la méditation du balcon du chapitre 1 n'est requise pour aucun trophée).
- guide.html : ligne « Guides pratiques » (Débuter, Manquables par chapitre, Feuille de route 100 %, Argent, Garages, Trophées), titres traduits via les clés de la Bible.

## 24/12/2026 (vague 20)
- Relecture des 3 articles parus depuis le matin : propres.
- Astuces de missions : 27 missions de plus ont une astuce confirmée par deux sources (119 sur 151) ; pour les 32 autres, aucune astuce ne concordait entre deux guides, rien n'est ajouté.

## 24/12/2026 (vague 21 : Bible 116 → 119 fiches)
- Comtés de Leonida (Vice-Dale, Mariana, Kelly, Leonard, Lummox), Easter eggs et secrets (sans quêtes de fin de partie), Distribution et doubleurs. Vérifiées sur deux sources ; phrases d'hésitation d'avant la sortie retirées ; l'article sur une carte issue d'une fuite n'est ni lié ni utilisé comme image.

## 24/12/2026 (vague 22)
- Bible 119 → 120 : « Épargne familiale et relation de Jason et Lucia » (Family Savings, objectifs d'épargne, argent liquide perdu à la mort, relation et profil criminel séparés), sans rien décrire des fins. 10 détails à source unique retirés par le vérificateur.
- Fiche « revenus passifs » abandonnée : deux guides concordent, le jeu n'en propose quasiment pas (aucune entreprise à acheter).

## 24/12/2026 (vague 23)
- Soluce, seconde passe avec d'autres guides : 19 récompenses et 16 astuces de plus (récompenses 140/151, astuces 135/151). Écartées : une astuce de la dernière mission qui dévoilait la fin, et une astuce sur le choix de tuer ou d'épargner Felipe (par prudence).
- Bible 120 → 124 : Kat Rosselli, Burim, Benedict Halifax, Felipe.

## 25/12/2026 (vague 24 : relecture et traductions)
- Relecture des articles du 24/12 au soir et du 25/12 (DLC solo, Silvex, Linkin Park et Korn, navire fantôme, coiffure de Lucia, Mothercore, mode Miami, South Park) : deux phrases internes retirées (navire fantôme, coiffure de Lucia), « motocross », « radio metal », concordance des temps, ancre « sortie.html ». Les articles dont le sens changeait ont été retraduits dans les 15 langues.
- Chinois traditionnel : le zh-TW de Google laissait des titres vides, des phrases en anglais et du simplifié. Le tw vient maintenant du zh converti par OpenCC (traduire.py et traduire_i18n.py, repli sur l'ancien comportement sans OpenCC) ; 8 articles et 141 clés i18n refaits.
- Clés i18n vides comptées comme absentes : 143 retraduites (pt, ja, zh, hi, ru, id, pl, vi) ; ed_std_i, resté en anglais, retraduit dans 15 langues. 7 versions d'articles vides ou restées en anglais retraduites.
- Soluce : 54 récompenses de missions s'affichaient en français dans les 16 langues (pas de champ « re » dans data/soluce/gta6.json) ; anglais ajouté, retraduction automatique. Récompense de Bad Driver neutralisée (elle dévoilait la mort possible d'un personnage).
- À voir avec Solange : 2 articles du 24/12 (épaves de Key Lento, Peewees) publiés en HTML seulement (fr + 5 langues), absents de data/articles.json, du sitemap et de l'index du journal. Noms figés : le possessif anglais se perd à la traduction (« Lucia Frisuren » en allemand, idem pl, tr).
