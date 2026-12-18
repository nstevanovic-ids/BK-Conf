# Films d'États

Chaque fiche État (`#/state/<code>`) peut s'ouvrir sur un film en boucle, muet et sans
commandes, plein écran sous l'en-tête, avec le titre de l'État, son drapeau et son code
en surimpression. Les États sans film gardent la fiche classique. Dans l'annuaire
(`#/states`), la carte d'un État filmé laisse apparaître le poster au survol (pas de
badge).

| Fichier | Rôle |
|---------|------|
| `<code>.mp4` | H.264 1280×720 (CRF 28, plafond 2,6 Mbit/s), sans son — écrans larges |
| `<code>-480.mp4` | H.264 854×480 (CRF 29, plafond 1,2 Mbit/s), sans son — téléphones (≤ 680 px) |
| `<code>.jpg` | poster (première image) : affiché avant lecture et en mouvement réduit |

Le manifeste `portail/data/videos.json` liste les États filmés ; le portail ne
cherche aucun fichier qui n'y figure pas.

## Ajouter un film

```bash
python scripts/encode_video.py BA-01 chemin/vers/video_brute.mp4
python scripts/build_portail.py --inline
```

Le script :
- fond les 15 premières images dans la fin de la vidéo : la boucle ne montre plus de
  coupe, la dernière image enchaîne sur la première ;
- supprime la piste son, produit les deux tailles et le poster, retire les métadonnées
  de la source (signature du générateur, vignette jointe) ;
- plafonne le débit : une source très détaillée (grain, accentuation) garde le même
  poids que les autres (≈ 5 Mo en 720p, ≈ 2 Mo en 480p) au lieu de le doubler ;
- inscrit l'État dans `videos.json`.

La vidéo brute n'est pas versionnée (≈ 20 Mo pour 15 s) : la conserver hors du dépôt.

## Comportement

- Lecture automatique en boucle, uniquement tant que le bandeau est visible (pause
  hors écran et onglet masqué). Aucun bouton, aucun son.
- `prefers-reduced-motion` ou économiseur de données : poster seul, la vidéo n'est
  pas chargée.

| État | Film | Durée | Contenu |
|------|------|-------|---------|
| BA-01 Bosanska Krajina | 2026-10-18 (v2), Grok Imagine | 14,4 s | Una (rapides, vue zénithale), village et minaret, rivière, rétroviseur au couchant, fleurs, guitariste en ville, drapeau de Bosanska Krajina au vent sur la vallée |
| BC-02 Bačka | 2026-10-19, Grok Imagine | 14,4 s | Petrovaradin sur le Danube, salaš dans les vergers, champs de tournesols, place de l'hôtel de ville de Subotica, plaine et canal au couchant, drapeau de Bačka au vent |
| BN-04 Banat | 2026-10-20, Grok Imagine | 14,4 s | Hôtel de ville à beffroi, lac et plage, rue piétonne fleurie, maison banatienne, collines sableuses, vignobles, drapeau du Banat au vent |
| BZ-05 Zapadna Bosna | 2026-10-21, Grok Imagine | 14,4 s | Cathédrale du Christ-Sauveur (vue zénithale), mosquée Ferhadija, forteresse Kastel sur le Vrbas, rafting dans le canyon du Vrbas, monastère orthodoxe, moulins et cascades de Krupa na Vrbasu, drapeau de Zapadna Bosna au vent |
| CG-06 Crna Gora | 2026-10-21, Grok Imagine | 14,4 s | Baie de Kotor au crépuscule, village côtier et promenade, vieille ville aux toits rouges vue du ciel, Perast et son campanile, vieille ville de Budva, drapeau de Crna Gora au vent sur les Bouches |
| CM-07 Černomorska | 2026-10-21, Grok Imagine | 14,7 s | Phare de Varna à l'aube, cathédrale de la Dormition, plage et palmiers, rue de vieille ville aux maisons en bois, salines roses, flamants, crique boisée, drapeau de Černomorska au vent. Fondu de bouclage raccourci à 8 images (`--fade 0.333`) : le drapeau n'entre qu'à 13,8 s |
| DA-08 Dalmacija | 2026-12-18, Grok Imagine | 14,4 s | Split et le palais de Dioclétien vus du ciel, cascades de Skradinski buk (Krka), Primošten sur sa presqu'île, l'Alka de Sinj, Zlatni rat à Bol, coucher de soleil sur la mer, drapeau de Dalmacija au vent. Montage de quatre sorties Grok (un clip complet et trois plans refaits en image vers vidéo) |
| DJ-09 Južna Dobruxa | 2026-12-18, Grok Imagine | 14,4 s | Barques sur le Danube à Silistra, lac de Srebarna, champs de tournesol et de blé, Balčik vu de la mer, cap Kaliakra et sa forteresse, phare de Šabla, drapeau de Južna Dobruxa au vent sur les blés. Sept clips en image vers vidéo, sortis vers 640 × 448 et agrandis en 1280 × 720 : image plus douce que les autres films |
| DR-10 Dubrovačka Republika | 2026-12-18, Grok Imagine | 14,4 s | Dubrovnik à l'aube vu des hauteurs, lacs de Mljet vus du ciel, danse folklorique de Konavle à Čilipi, Orebić au pied du Sveti Ilija, baie de Skrivena luka à Lastovo, port de Cavtat au couchant, escaliers des Jésuites à Dubrovnik au crépuscule, drapeau de Dubrovačka Republika au vent devant une place baroque. Huit clips en image vers vidéo, sortis vers 672 × 448 : image douce, comme DJ-09 |
| GV-11 Vzhodna Goriška | 2026-12-18, Grok Imagine | 14,4 s | Saint-Georges de Piran au-dessus de la mer, rafting sur la Soča, vignes de Goriška Brda sous les Alpes juliennes, pont de Solkan sur la Soča, lipizzans au pré à Lipica, gorge de Škocjan, salines de Sečovlje au soir, drapeau de Vzhodna Goriška au vent sur une terrasse au-dessus d'une ville vénitienne au bord de la mer. Huit clips en image vers vidéo, sortis vers 672 × 448 : image douce |

### Photos sources (Wikimedia Commons)

Les films de 2026-12 partent de photos sous licence libre, animées par Grok Imagine.

- **DA-08** : palais de Dioclétien et Zlatni rat, dronepicr (CC BY 2.0) ; Skradinski buk,
  Skot (CC BY-SA 4.0) ; Primošten, Carsten Steger (CC BY-SA 4.0) ; Alka de Sinj (`Akar 1.jpg`),
  PJL (GFDL, CC BY 2.5) ; coucher de soleil à Zadar, MarioMagdic (CC BY 4.0).
- **DJ-09** : Danube à Silistra, Adam Jones (CC BY-SA 2.0) ; lac de Srebarna, Ivelin Minkov
  (CC BY-SA 3.0) ; champs de Tvarditsa (Šabla), Don kokone (domaine public) ; Balčik vu de la
  mer (`Balchik Bulgaria aerial photo from the Black Sea.jpg`, Flickr, CC BY-SA 2.0) ; cap
  Kaliakra, Diego Delso (CC BY-SA 4.0) ; phare de Šabla, MrPanyGoff (CC BY-SA 3.0).
- **DR-10** : Dubrovnik à l'aube (`Casco viejo de Dubrovnik, Croacia, 2014-04-14, DD 07.JPG`),
  Diego Delso (CC BY-SA 3.0) ; lacs de Mljet, dronepicr (CC BY 2.0) ; danse folklorique à
  Čilipi (`Cilipi Folkdance.jpg`), Fridolin freudenfett (CC BY-SA 4.0) ; Orebić
  (`K00 149 Sveti Ilija.jpg`), Falk2 (CC BY-SA 4.0) ; Skrivena luka à Lastovo, Dijana Župan
  (CC BY-SA 4.0) ; Cavtat (`Cavtat 2014-09.JPG`), Zinneke (CC BY-SA 3.0) ; escaliers des
  Jésuites (`Escales a Dubrovnik.JPG`), Joanbanjo (CC BY-SA 3.0).
- **GV-11** : Saint-Georges de Piran (`Cerkev svetega Jurija, Piran (St. George's Parish
  Church, Piran).jpg`), Petar Milošević (CC BY-SA 4.0) ; rafting sur la Soča
  (`Rafting river Soča 1.jpg`), malenki (CC BY-SA 3.0) ; Goriška Brda, neiljs (CC BY 2.0) ;
  pont de Solkan (`PontediSalcano.jpg`), Tiesse (domaine public) ; Lipica, KLMircea
  (CC BY-SA 2.0) ; Škocjan, Jakub Hałun (CC BY 4.0) ; salines de Sečovlje, Ekke (CC BY 2.0).

Le film de Baraña (BR-04, 2026-10-20) est retiré du portail le 2026-11-05 : l'État est fondu dans
Slavonija (ADR 2026-11-05-passe-de-fondation.md). La vidéo brute reste hors dépôt.
