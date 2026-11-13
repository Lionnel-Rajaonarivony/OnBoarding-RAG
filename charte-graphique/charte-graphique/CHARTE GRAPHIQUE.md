# CHARTE GRAPHIQUE – Invoice Manager

**Version 1.0 – 12/11/2026** · Design system de l'application de rapprochement des paiements bancaires et des factures GP.
Rédigée par l'assistant dans le rôle d'une **designer senior** (identité, interface, accessibilité, dataviz), à partir du code
réel de l'application, de la palette que tu as imposée et de tout ce que tu as demandé depuis le 28/10.

| | |
|---|---|
| **Pour qui** | l'équipe produit et développement ; toute personne qui maquette, développe ou documente un écran |
| **Source de vérité** | [`app.css`](../invoice/src/main/resources/static/css/app.css), bloc `:root` (les *tokens*). Cette charte **décrit** ; le CSS **fait foi** |
| **Dossiers** | `reference/` (captures à réaliser, voir `reference/LISTE DES CAPTURES.md`) · `assets/` (logo, icônes, planches SVG, inventaire) |
| **Documents voisins** | `CONVENTION.md` (règles du projet) · `SCENARIO.md` (logique métier) · `SKILL.md` (bonnes pratiques générales) |

Légende : **[En place]** = ce que l'application fait aujourd'hui (vérifié dans le code) · **[À valider]** = recommandation de la
designer, **pas encore décidée** · **D1…D19** = constats de la revue de design (chapitre 17).

> **Méthode et limites de la revue.** Les constats visuels viennent (1) de la lecture complète du CSS et des gabarits, (2) de
> **rendus de contrôle** : pages rendues avec des données factices, reliées au vrai `app.css` / `app.js` et photographiées avec
> Edge (1440, 1920, 768 et 390 px), (3) de **mesures de mise en page** (largeurs réelles des tableaux) et (4) de calculs de
> contraste WCAG. L'application connectée à la base n'a **pas** été ouverte : les captures de `reference/` serviront à confirmer.
> Aucun test avec un lecteur d'écran n'a été fait.

---

## 1. Vision et principes

### 1.1 Positionnement
Invoice Manager est un **outil de travail de finance** : des équipes y passent des heures à rapprocher des montants. Le design
doit donc être **calme, lisible, dense sans être serré, et fiable**. Il ne cherche ni à séduire ni à surprendre : il cherche
à ce qu'on **ne se trompe pas** et qu'on **aille vite**.

**Personnalité** : sobre · précise · institutionnelle · rassurante. **Ce que l'interface n'est pas** : décorative, colorée,
bavarde, animée.

### 1.2 Les 10 principes
1. **Les données d'abord.** Un chiffre, un statut ou une date est l'élément le plus visible ; le reste s'efface.
2. **Aligné et symétrique.** Tout est sur une grille ; ce qui est « sous » une colonne est exactement sous elle (règle de
   l'utilisateur, répétée à chaque écran).
3. **Une chose, une apparence.** Un badge, un bouton, un message a la **même forme partout** ; seule sa **couleur de sens** change.
4. **La couleur dit un sens, jamais une décoration** : vert = terminé, bleu = en cours, jaune = en attente, rouge = problème,
   gris = pas commencé. Toujours doublée d'une **icône et d'un libellé**.
5. **Le texte reste en encre.** On ne colorie ni le mot d'un statut ni un montant ; la couleur est sur la bordure, la teinte et l'icône.
6. **Peu d'éléments.** Quatre couleurs de base, deux graisses, une famille d'icônes, un seul rayon principal. Retirer vaut mieux qu'ajouter.
7. **Le même vocabulaire.** Mêmes mots pour les mêmes choses (« Open … », « New … », « Edit », statuts en capitales).
8. **L'interface prévient.** Une action irréversible est confirmée avec sa conséquence ; une erreur dit **quoi, pourquoi, que faire**.
9. **Pas d'information cachée par la couleur seule** et **pas de détail essentiel hors écran** (voir le constat D1).
10. **Le moins de mouvement possible.** Quelques transitions de 150 ms ; rien n'anime la lecture des données.

---

## 2. Identité

### 2.1 Logo
- **Fichier** : `assets/images/datamine-logo.png` · 1352 × 197 px · fond **transparent**.
- **Composition** : une marque hexagonale en **deux bleus** (`#6088A4` ardoise, `#84C0D8` bleu clair, ombre `#406C84`) suivie du
  **mot-symbole blanc** (`#FCFCFC`). La marque occupe environ 20 % de la largeur (x 11 → 275 px).
- **Fond obligatoire : sombre.** Le mot-symbole est blanc : sur `#FFFFFF` ou `#F3F3F3` il **disparaît**. Il vit uniquement dans la
  barre de navigation (`#313030`, contraste du blanc 13,16 : 1).
- **Taille [En place]** : largeur **168 px** (148 px sous 768 px), hauteur max 42 px (36 px), `object-fit: contain`, hauteur visible ≈ 24 px.
- **Zone de protection [À valider]** : la **moitié de la hauteur du logo** (≈ 12 px à 168 px) sur les 4 côtés ; la barre de 54 px la respecte.
- **Taille minimale [À valider]** : 120 px de large.
- **Interdits** : déformer ; recolorer ; ajouter une ombre ou un contour ; poser sur une photo ou sur un fond clair ; le réduire sous 120 px ; l'écrire en texte.
- **Dette** : seul un **PNG** est fourni. Demander au propriétaire de la marque le **SVG maître** et sa charte (couleurs officielles, versions monochromes) ; la marque `#6088A4` est très proche de l'accent de l'application (`#608BA6`), à confirmer comme intentionnel.

### 2.2 Nom et signature
Application : **Invoice Manager** (pied de page : « Invoice Manager © 2026 »). Titre de page du navigateur : le nom de l'écran.
Le logo porte l'identité de l'entreprise ; le **nom du produit** n'apparaît que dans le pied de page et la documentation.

### 2.3 Ton de voix
Neutre, factuel, **à l'impératif pour les actions** (« Choose a CSV or Excel file »), au passé pour les résultats (« Client Acme
created. »). Phrases complètes terminées par un point. Aucun point d'exclamation, aucun humour, aucune formule de politesse
(« Please »). Détail et formats de message : chapitre 12.

---

## 3. Couleur

### 3.1 Principes
**Quatre couleurs de base**, choisies par l'utilisateur, plus une **échelle de statut** réservée au sens. Tout le reste est
**dérivé** (teintes, transparences). Une couleur n'est jamais écrite en dur dans un gabarit : elle vient d'un token.

![Palette](assets/palette.svg)

### 3.2 Palette de base **[En place]**
| Couleur | Hex | Tokens | Rôle |
|---|---|---|---|
| **Accent** | `#608BA6` | `--accent` `--border` `--muted` `--status-progress` | Liens, bordures des cartes et des champs, icônes d'accent, sélection, bouton principal, texte secondaire |
| **Encre** | `#313030` | `--ink` `--nav-bg` `--accent-hover` | Tout le texte, barre de navigation, survol du bouton principal |
| **Fond** | `#F3F3F3` | `--bg` `--surface-alt` `--border-soft` | Fond de page, barres d'outils de carte, en-têtes de tableau, séparateurs doux |
| **Surface** | `#FFFFFF` | `--surface` | Cartes, champs, popups |

Remarque de conception : **un seul hex (`#608BA6`) porte quatre rôles** (accent, bordure, texte secondaire, statut « en cours »).
C'est économique mais cela empêche d'ajuster l'un sans toucher aux autres (constat D2).

### 3.3 Dérivés (calculés à partir de la base) **[En place]**
| Token | Valeur | Aspect sur blanc | Usage |
|---|---|---|---|
| `--accent-tint` | `rgba(96,139,166,.14)` | `#E9EFF3` | Survol d'une ligne cliquable, ligne d'audit ouverte, pastille activée, période active |
| teinte de badge | statut à 12 % | `#E2F4E2` / `#ECF1F4` / `#FEF6E3` / `#F9E7E7` / `#F1F1F0` | Fond d'un badge de statut |
| teinte de message | statut à 10 % | `#E7F6E7` / `#EFF3F6` / `#FEF7E8` / `#FAEBEB` | Fond d'un message |
| `--chart-grid` | `rgba(49,48,48,.12)` | `#E6E6E6` | Grille des graphiques |
| `--focus-ring` | `0 0 0 3px rgba(96,139,166,.18)` | `#E2EAEF` | Anneau de focus (constat D3) |
| fond de popup | `rgba(49,48,48,.4)` | — | `::backdrop` des popups |

### 3.4 Règles d'usage
- **Répartition visuelle** : ~90 % surfaces claires (`#FFFFFF` et `#F3F3F3`), ~8 % encre (texte, navigation), **< 5 % accent** (bordures, liens, un bouton plein par zone). Le jaune, le vert et le rouge n'apparaissent **que** pour un sens.
- **Un seul bouton plein par zone** (l'action principale). Les autres sont en contour.
- **Les couleurs de statut** ne servent jamais d'accent décoratif (pas de titre vert, pas de fond rouge d'un bouton hors confirmation de suppression).
- **Texte** : toujours `--ink` ; `--muted` (= accent) seulement pour le secondaire (libellés, légendes, aides) **à condition que le contraste le permette** (constat D2).
- **Bordures** : `--border` (accent, 1 px) pour les conteneurs et champs ; `--border-soft` pour les séparateurs internes.
- **Pas de dégradé, pas d'ombre colorée, pas de transparence décorative.**

### 3.5 Échelle de statut **[En place]**
| Sens | Couleur | Icône (Bootstrap Icons) | Statuts |
|---|---|---|---|
| **Terminé** | `#0CA30C` `--status-done` | `check-circle-fill` | COMPLETED · VALIDATED · ACTIVE · SUCCESS |
| **En cours** | `#608BA6` `--status-progress` | `circle-half` | PARTIAL |
| **En attente** | `#FAB219` `--status-waiting` | `hourglass-split` | PENDING GP VALIDATION · PENDING VALIDATION |
| **Problème** | `#D03B3B` `--status-problem` | `x-circle-fill` | NOT RESOLVED · FAILURE |
| **Pas commencé / éteint** | `#898781` `--status-none` | `circle` (NOT MATCHED) · `dash-circle` (INACTIVE) · `slash-circle` (IGNORED) | NOT MATCHED · INACTIVE · IGNORED |

Construction d'un badge de statut : **bordure 1 px** de la couleur + **fond à 12 %** de la couleur + **icône** de la couleur +
**texte en encre, capitales, 12 px, graisse 600**. Le sens ne repose jamais sur la couleur seule.

![Statuts et messages](assets/statuts-et-messages.svg)

### 3.6 Puces des GP invoices **[En place]**
Une GP liée à un paiement reçoit une puce (carré de 8 px + son identifiant) dont la couleur suit l'**ordre de création** pour
qu'elle ne change pas quand on en ajoute : 1ʳᵉ, 3ᵉ, 5ᵉ, 7ᵉ = **accent** `#608BA6` ; 2ᵉ, 4ᵉ, 6ᵉ, 8ᵉ et suivantes = **encre** `#313030`.
Ce sont les seules couleurs hors échelle de statut ; elles servent à relier visuellement une GP à son historique.

### 3.7 Couleurs des graphiques **[En place]**
- **Une seule couleur** (`#608BA6`) pour toute série non liée à un statut (Top clients, Payments per day).
- **Couleurs de statut** pour le camembert « Matching status » : lues sur la bordure du badge du tableau jumeau (donc **toujours identiques** à l'échelle de statut).
- **Grille** `#E6E6E6`, axes en `--muted`, étiquettes de catégorie en encre.
- Pas de palette catégorielle multi-couleurs : l'application n'a pas encore besoin de plus d'une série.

### 3.8 Contrastes (WCAG 2.2, mesurés) **[En place]**
| Paire | Ratio | Verdict |
|---|---|---|
| Encre sur blanc / sur fond | **13,16** / **11,86** | AA et AAA : tout le texte courant |
| Blanc sur encre (navigation) | 13,16 | AA et AAA |
| **Accent sur blanc** (texte secondaire, liens, libellés) | **3,66** | **Échec AA pour le texte < 18,66 px gras** (4,5 requis) – D2 |
| Accent sur fond `#F3F3F3` (barres d'outils, en-têtes de tableau) | **3,30** | Échec AA texte |
| **Blanc sur accent** (bouton principal, 14 px / 600) | **3,66** | Échec AA texte – D2 |
| Blanc sur rouge `#D03B3B` (bouton de suppression) | 4,80 | AA |
| Rouge sur blanc | 4,80 | AA (mais le texte reste en encre) |
| Vert `#0CA30C` sur blanc | 3,35 | Icône / bordure seulement (3:1 requis pour un élément graphique) |
| Gris `#898781` sur blanc | 3,59 | Icône / bordure seulement |
| **Jaune `#FAB219` sur blanc** | **1,83** | **Jamais en texte** ; en icône il est sous 3:1 → le **libellé en encre** porte le sens |
| Encre sur teintes de statut (12 %) | 11,0 à 12,2 | AAA |
| Bordure accent / blanc (champs, boutons, cartes) | 3,66 | Conforme (3:1 requis pour un composant) |
| Séparateur `#F3F3F3` / blanc | 1,11 | Décoratif seulement, jamais porteur de sens |
| Anneau de focus `#E2EAEF` / blanc | **1,22** | Insuffisant – D3 |

### 3.9 Recommandations de couleur **[À valider]**
1. **Séparer `--muted` d'`--accent`** et créer **`--accent-strong` ≈ `#4D6F85`** (contraste **5,35** sur blanc, **4,82** sur `#F3F3F3`) pour **tout texte** secondaire, lien ou libellé. Garder `#608BA6` pour les bordures, remplissages et icônes. Impact visuel faible (un ton plus profond), gain AA complet.
2. **Bouton principal** : remplir avec `--accent-strong` (texte blanc 5,35) ; survol encre inchangé.
3. Si l'utilisateur tient à `#608BA6` plein pour le bouton, alors **texte encre** sur le bouton (13,16 contre 3,66 : lisible, mais change la personnalité).
4. Prévoir `--status-waiting-text` inutile : le jaune n'est jamais du texte, la règle suffit.

---

## 4. Typographie

### 4.1 Famille et graisses **[En place]**
- **Inter** (Google Fonts, CDN) en **400 (regular)** et **600 (semi-bold)** uniquement ; repli `sans-serif`.
- Corps : **0,93 rem** (≈ 14,9 px) · couleur encre · interligne Bootstrap 1,5.
- **Deux graisses seulement** : 400 pour le texte courant, 600 pour tout ce qui doit ressortir (titres, libellés, montants, boutons). Pas de 700, pas d'italique décoratif.

### 4.2 Échelle typographique (telle que construite)
| Usage | Taille | px | Graisse | Particularités |
|---|---|---|---|---|
| Valeur de KPI | 1,6 rem | 25,6 | 600 | chiffres **proportionnels**, interligne 1,2 |
| Titre de page (h1) | 1,5 rem (1,25 rem ≤ 768) | 24 (20) | 600 | |
| Titre de formulaire / popup (h1) | 1,35 rem (1,2 rem ≤ 576) | 21,6 (19,2) | 600 | |
| Valeur de tuile de matching | 1,3 rem | 20,8 | 600 | `.is-text` : 0,95 rem |
| Titre de carte (h2) | 0,95 rem | 15,2 | 600 | avec icône |
| **Corps** | **0,93 rem** | **14,9** | 400 | |
| Tableau | 0,9 rem | 14,4 | 400 | `.amount` en 600, chiffres **tabulaires** |
| Champ de formulaire | 0,9 rem | 14,4 | 400 | |
| Bouton | 0,88 rem | 14,1 | 600 | |
| Lien de navigation / message / suggestion | 0,88 rem | 14,1 | 400 | |
| Bouton de filtre / fil d'Ariane / zone utilisateur | 0,85 rem | 13,6 | 600 / 400 | |
| Libellé de formulaire | 0,85 rem | 13,6 | 600 | |
| Pied de carte, résumé de filtres, boutons de navigation | 0,82 rem | 13,1 | 400 / 600 | |
| Légende, aide, erreur de champ, lien « Open … » | 0,8 rem | 12,8 | 400 / 600 | |
| Bouton d'action de ligne | 0,78 rem | 12,5 | 600 | |
| Libellé de KPI / de tuile, `dt` d'une liste clé-valeur | 0,75 – 0,78 rem | 12 – 12,5 | 600 | |
| Badge, « Optional » | 0,75 rem | 12 | 600 / 400 | interligne 1,4 |
| **Micro-libellé** (étiquette de filtre, en-tête de tableau) | **0,72 rem** | **11,5** | 600 | **capitales**, espacement +0,3 / +0,4 px, couleur `--muted` (D2, D4) |
| Icône d'état vide | 2,2 rem | 35,2 | — | |

### 4.3 Règles typographiques
- **Capitales** : statuts, en-têtes de tableau, étiquettes de filtre (par CSS, `text-transform`). Jamais dans une phrase.
- **Casse de phrase** pour tous les boutons, titres et messages (« New payment », « Payment list »).
- **Italique** : uniquement pour une **valeur absente** (« None », « Not provided », « No description ») et en `--muted`.
- **Chiffres** : **tabulaires** dans les colonnes (alignement des décimales) ; **proportionnels** dans les KPI (lecture d'un chiffre isolé).
- **Alignement** : texte à gauche, **nombres à droite**, centré seulement pour les états vides et les pages d'erreur.
- **Longueur** : une ligne par cellule (`white-space: nowrap`) ; au-delà de ~40 caractères la description est coupée par le serveur avec « … » et l'**info-bulle** montre le texte complet.
- **Pas de soulignement** sauf survol d'un lien et lien « Clear all ».
- **Taille minimale [À valider]** : 12 px (0,75 rem). Les micro-libellés à 11,5 px sont **sous** ce seuil et en faible contraste (D4).
- **Auto-héberger Inter [À valider]** (D16) : indépendance du réseau et conformité (Google Fonts).

---

## 5. Espacement et grille

### 5.1 Conteneurs **[En place]**
| Élément | Valeur |
|---|---|
| Largeur max. du contenu | **1350 px** (barre de navigation et pages de listes / vues) ; **960 px** pour formulaires et pages d'erreur (`.narrow`) ; **420 px** pour la connexion |
| Marges latérales (`--pad-x`) | **20 px** (14 px ≤ 768 px) |
| Marge de page | 28 px en haut, 45 px en bas (18 / 30 ≤ 768 px) |
| Barre de navigation | hauteur min. 54 px ; espace entre éléments 28 px |

### 5.2 Échelle d'espacement (telle que construite)
Les valeurs **réellement utilisées** : **2 · 4 · 5 · 6 · 8 · 9 · 10 · 11 · 12 · 14 · 16 · 18 · 20 · 28 · 40 · 45 · 56 px**. Les plus fréquentes :
- **Entre cartes / grilles** : 20 px (KPI, `top-grid`, marges de carte).
- **Dans une grille de filtres** : 12 px · **de formulaire** : 14 px · **entre boutons** : 8 px (6 px pour les boutons d'action).
- **Remplissages** : barre d'outils 14 × 20 · filtres 14 × 20 · cellule de tableau 12 × 16 (compact 9 × 12) · corps de formulaire 20 × 20 · pied 14 × 20 · tuile KPI 16 × 18 · tuile de matching 10 × 12 · message 10 × 14 (gauche 42 px pour l'icône) · badge 2 × 8.

**[À valider]** Normaliser sur une **échelle de 4 px** (4 · 8 · 12 · 16 · 20 · 24 · 32 · 40) exposée en tokens `--space-1…8` : aujourd'hui les valeurs 5, 9, 11, 18 sont des écarts historiques (D14).

### 5.3 Grilles **[En place]**
| Grille | Définition | Où |
|---|---|---|
| Filtres | `repeat(auto-fit, minmax(170px, 1fr))`, écart 12 px | toutes les listes |
| Formulaires | `repeat(auto-fit, minmax(180px, 1fr))`, écart 14 px | tous les formulaires |
| KPI | 4 colonnes égales, écart 20 px (2 ≤ 992 px ; 1 ≤ 576 px) | dashboard |
| Deux cartes | 2 colonnes égales (1 ≤ 992 px), hauteurs égales | dashboard, vue d'un paiement |
| Tuiles de matching | `auto-fit, minmax(130px, 1fr)`, écart 12 px | vue d'un paiement |

**Règle d'alignement** : sur deux lignes de filtres, les colonnes sont **identiques** : ce qui est « sous » Clients est sous Clients (dates), sous Countries (date fin), sous Status (pastille), sous Currency (pastille) ; les boutons occupent **deux colonnes** sous les pastilles.

---

## 6. Formes, bordures, élévation

### 6.1 Rayons **[En place]**
| Rayon | Éléments |
|---|---|
| **6 px** (`--radius`) | cartes, champs, boutons, tuiles, messages, popups, panneaux |
| **4 px** (`--radius-badge`) | badges, compteurs, puces de filtre, éléments de la liste de suggestions |
| **999 px** | pastille à bascule |
| 50 % | avatar de client |
| 2 px | carré de la puce GP |

### 6.2 Bordures
**1 px** `--border` (accent) sur tous les conteneurs interactifs (carte, champ, bouton, tuile). Séparateurs internes en
`--border-soft` (quasi invisibles : 1,11:1). Une **barre d'accent de 3 px à gauche** marque une ligne cliquable survolée ou ouverte ;
une barre de **4 px** de la couleur du sens marque un message.

### 6.3 Élévation (ombres)
| Niveau | Ombre | Éléments |
|---|---|---|
| 0 | aucune | tout ce qui est dans une carte |
| 1 | `0 1px 2px rgba(49,48,48,.06)` | cartes, tuiles KPI, panneaux |
| 2 | `0 8px 24px rgba(49,48,48,.18)` | liste de suggestions |
| 3 | `0 12px 32px rgba(49,48,48,.25)` + fond `rgba(49,48,48,.4)` | popups |

Couches (`z-index`) : suggestions **20** ; popups natives dans la couche supérieure du navigateur. **[À valider]** Exposer les
niveaux en tokens `--z-dropdown`, `--z-dialog` (D14).

---

## 7. Iconographie

### 7.1 Famille **[En place]**
**Bootstrap Icons 1.11.3** (police chargée par CDN). **67 icônes** utilisées, toutes copiées en SVG dans `assets/icons/`
(viewBox 16 × 16, `fill="currentColor"` : elles prennent la couleur du texte). Style : **contour** par défaut, **plein** (`-fill`)
uniquement pour les statuts et les messages (succès, erreur, info, avertissement).

### 7.2 Tailles et couleurs
| Contexte | Taille | Couleur |
|---|---|---|
| Titre de page / en-tête de formulaire (carré 40 px) | 1,2 rem | accent |
| Titre de carte, bouton, texte | taille du texte | couleur du texte / accent pour les KPI |
| Flèches de tri, croix de chip, aide ⓘ | 0,7 – 0,8 rem | `--muted` |
| Badge de statut | 12 px | couleur du statut |
| Message | 16 px | couleur du sens |
| État vide | 2,2 rem | `--muted` |

### 7.3 Règles
1. **Toujours un libellé** avec l'icône (sauf flèches de tri, chevrons de dépliage, croix de chip).
2. Une icône = **un sens**. Ne jamais réutiliser une icône de statut pour autre chose.
3. Les icônes de contenu sont **décoratives** (pas lues) ; une icône **seule** qui porte un sens a `role="img"` et `aria-label` (ex. ⓘ des KPI).
4. Une nouvelle icône est **inscrite** dans le dictionnaire ci-dessous **et** dans `assets/README.md`.

### 7.4 Dictionnaire sémantique (essentiel ; inventaire complet dans `assets/README.md`)
| Concept | Icône | | Concept | Icône |
|---|---|---|---|---|
| Accueil (fil d'Ariane) | ![](assets/icons/house-door.svg) `house-door` | | Nouveau / ajouter | ![](assets/icons/plus-lg.svg) `plus-lg` |
| Modifier | ![](assets/icons/pencil-square.svg) `pencil-square` | | Supprimer | ![](assets/icons/trash3.svg) `trash3` |
| Voir / aperçu | ![](assets/icons/eye.svg) `eye` | | Annuler / délier | ![](assets/icons/x-circle.svg) `x-circle` |
| Enregistrer | ![](assets/icons/check-circle.svg) `check-circle` | | Valider | ![](assets/icons/check2-circle.svg) `check2-circle` |
| Lier | ![](assets/icons/link-45deg.svg) `link-45deg` | | Filtrer | ![](assets/icons/funnel.svg) `funnel` |
| Importer | ![](assets/icons/upload.svg) `upload` | | Pièce jointe | ![](assets/icons/paperclip.svg) `paperclip` |
| Paiements | ![](assets/icons/receipt-cutoff.svg) `receipt-cutoff` | | GP invoice | ![](assets/icons/receipt.svg) `receipt` |
| Clients | ![](assets/icons/people.svg) `people` | | Sans client | ![](assets/icons/person-x.svg) `person-x` |
| Tableau de bord | ![](assets/icons/speedometer2.svg) `speedometer2` | | Audit | ![](assets/icons/shield-check.svg) `shield-check` |
| Devises | ![](assets/icons/currency-dollar.svg) `currency-dollar` | | Utilisateurs | ![](assets/icons/person-gear.svg) `person-gear` |
| Voir le tableau | ![](assets/icons/table.svg) `table` | | Voir le graphique | ![](assets/icons/bar-chart.svg) `bar-chart` |
| Aide / info | ![](assets/icons/info-circle.svg) `info-circle` | | Lien « Open … » | ![](assets/icons/arrow-right.svg) `arrow-right` |
| Succès / terminé | ![](assets/icons/check-circle-fill.svg) `check-circle-fill` | | Erreur / problème | ![](assets/icons/x-circle-fill.svg) `x-circle-fill` |
| Poste (job position) | ![](assets/icons/briefcase.svg) `briefcase` | | | |
| En attente | ![](assets/icons/hourglass-split.svg) `hourglass-split` | | En cours | ![](assets/icons/circle-half.svg) `circle-half` |
| Pas commencé | ![](assets/icons/circle.svg) `circle` | | Avertissement | ![](assets/icons/exclamation-triangle-fill.svg) `exclamation-triangle-fill` |

---

## 8. Composants

Chaque composant est décrit par : **anatomie**, **dimensions**, **états**, **règles**, **classes CSS**. Les captures de référence sont
indiquées par leur code (voir `reference/LISTE DES CAPTURES.md`).

### 8.1 Navigation (`.app-nav`) – captures C01, C02, R08
- **Barre** pleine largeur `#313030`, contenu centré (max 1350 px), hauteur min. **54 px**.
- **Gauche** : logo (168 px). **Centre** : liens (6 pour un admin : Payments, Clients, GP invoices, Currencies, Users, Audit logs ; 4 pour un member). **Droite** : icône + nom de l'utilisateur, boutons contour « Change my password » et « Log out ».
- **Liens** : texte `#F3F3F3` 0,88 rem, remplissage 6 × 12, rayon 6 ; **survol** : fond blanc à 10 %, texte blanc.
- **Boutons de la zone utilisateur** : contour blanc à 35 %, transparents ; survol blanc à 12 %.
- **Règles** : pas d'état « page active » aujourd'hui (**[À valider]** : souligner / teinter le lien de la page courante, D17). Sous 768 px les éléments passent à la ligne, logo 148 px.

### 8.2 En-tête de page et fil d'Ariane – capture C03
- **Fil d'Ariane** : 0,85 rem, `--muted`, icône maison, chevrons, **page courante en encre semi-gras** ; marge basse 18 px.
- **En-tête** : titre (1,5 rem / 600) avec **icône carrée 40 × 40** (`.title-icon`, fond `#F3F3F3`, icône accent), **description** en `--muted`, **actions** à droite (« Import », « New payment », « Back »…), espacement 8 px, passage à la ligne autorisé.
- **Règles** : un seul titre par page ; actions de création en bouton contour « New … » ; l'action destructive n'est **jamais** dans l'en-tête.
- **Constat D6** : l'icône carrée a le **même fond que la page** (`#F3F3F3`) → aucun carré visible, l'icône « flotte ». À corriger (fond blanc + bordure `accent-tint`, comme les icônes d'en-tête de formulaire qui, elles, sont posées sur une carte blanche).

### 8.3 Cartes – captures E06, C20
| Variante | Description |
|---|---|
| `.content-card` | Fond blanc, bordure 1 px accent, rayon 6, ombre niveau 1, `overflow: hidden`. Contient **barre d'outils → filtres → résumé → tableau → pied** |
| `.card-toolbar` | Fond `#F3F3F3`, 14 × 20, titre h2 (0,95 rem / 600, icône) + compteur ou actions à droite |
| `.form-card` | Même carte ; **en-tête** (icône carrée, h1, une phrase), **messages**, **corps**, **pied** sur fond `#F3F3F3` avec boutons à droite |
| `.panel` | Carte repliable (`<details>`), résumé en accent semi-gras (voir 8.11) |
| `.kv` | Liste **clé / valeur** : libellé `--muted` 0,78 rem / 600 à gauche, valeur 600 alignée **à droite**, séparateurs `--border-soft`. **D7** : sur une carte de 1300 px le libellé et la valeur sont très éloignés (constat) |
- **Règles** : jamais de carte dans une carte ; une carte contient **un sujet** ; marge entre cartes 20 px.

### 8.4 Boutons – captures C21, C22, C23, S02, S03, S06
| Type | Classes | Anatomie | États |
|---|---|---|---|
| **Principal** | `.btn.btn-primary`, `.filter-button` | fond accent, texte blanc, 36–38 px de haut, icône + libellé, 600 | survol/actif : fond **encre** ; désactivé : opacité atténuée |
| **Secondaire** | `.btn.btn-light`, `.reset-button` | fond blanc, bordure accent, texte encre (Reset : `--muted`) | survol : fond `#F3F3F3` |
| **D'en-tête** | `.btn-new` | fond blanc, bordure accent, texte encre | **survol/focus : fond accent, texte blanc** |
| **Suppression (confirmation)** | `.btn-danger` | fond `#D03B3B`, texte blanc (4,80) | survol : rouge à 80 % + noir ; **uniquement** dans la popup de confirmation d'une suppression |
| **D'action de ligne** | `.btn-action` (+ `.btn-view/.btn-edit/.btn-delete`) | **128 × 32 px**, bordure accent, icône + libellé 0,78 rem / 600 | survol : `#F3F3F3` ; désactivé : opacité 45 %, aucun clic |
| **Pager** | `.btn-action.btn-pager` | 96 × 32 px | idem |
| **Bascule de vue** | `.btn-action.view-toggle` | largeur auto (min. 116 px) | idem |
| **Détail** | `.btn-detail` | carré 24 × 24, icône « + / − » | survol : teinte d'accent |
| **Pastille à bascule** | `.toggle-chip` | voir 8.5 | |
| **Lien d'action** | `.open-link`, `.invoice-number`, `.attachment-link` | texte accent 600, **sans soulignement**, flèche « → » pour « Open … » | survol : encre + souligné |
- **Règles** : **un seul bouton plein par zone** ; l'ordre d'un pied de formulaire est **Cancel puis Save** (Save à droite) ; icône à gauche du libellé (8 px) ; jamais deux boutons de couleurs de sens différentes côte à côte hors popup de suppression.
- **Constat D1** : trois boutons de **128 px** dans la colonne Actions de la liste des paiements suffisent à pousser le tableau hors de sa carte (voir chapitre 17).

### 8.5 Badges, compteurs et pastilles – captures C12, C16, C17, C18
Tous partagent **la même forme** : `inline-flex`, remplissage 2 × 8, bordure 1 px, **rayon 4**, 0,75 rem / 600, interligne 1,4, sans retour à la ligne.
| Composant | Classe | Particularités |
|---|---|---|
| Compteur | `.record-count` | fond `#F3F3F3`, bordure accent, valeur formatée (`1,234`) |
| **Badge de statut** | `.status-badge[data-status]` | capitales, couleur de sens (bordure + fond 12 % + icône), texte encre (3.5) |
| Badge de devise | `.currency-badge` | fond `#F3F3F3` ; dans un montant : **largeur mini 3,25 rem, centré** pour que tous les montants finissent au même endroit |
| Puce GP | `.gp-chip` + `.gp-dot` | 0,8 rem, bordure de la couleur de la puce (3.6), carré de 8 px |
| Chip de filtre actif | `.filter-chip` | fond blanc, texte + croix `×` 0,7 rem `--muted` ; **tout le chip est cliquable** pour retirer le filtre |
| **Pastille à bascule** | `.toggle-chip` (case à cocher masquée dans un `label`) | **pilule 36 px** (rayon 999), bordure accent, icône `--muted` ; **activée** : fond `accent-tint` + icône remplacée par une **coche pleine** accent ; survol `#F3F3F3` ; focus : anneau |
- **Règles** : un badge ne contient **qu'un statut** ; jamais de couleur de texte ; un compteur n'est pas un statut (neutre).

### 8.6 Tableaux – captures E06, E10, C14, C15, C44, S01
- **Structure** : `.table` (Bootstrap) + `.table-compact` pour les sous-tableaux. Une carte → `table-responsive` (défilement horizontal **dans** la carte).
- **En-tête** : fond `#F3F3F3`, bordure basse 1 px accent, **capitales 0,72 rem / 600, +0,4 px, `--muted`**, remplissage 11 × 16 (compact 9 × 12).
- **Corps** : 0,9 rem, remplissage 12 × 16, séparateur `--border-soft`, cellules sur **une ligne**.
- **Colonnes** : texte à gauche ; **montants à droite** (`.num`, chiffres tabulaires) avec **badge de devise de largeur fixe** (`.money`) ; dates ISO ; statut en badge ; actions en dernier.
- **Valeur absente** : « None » (montant, pièce jointe), « Not provided » (client, pays), « No description », « Not assigned » : **italique `--muted`**.
- **Survol** : toute la **ligne** passe à `#F3F3F3` (**cellule Actions comprise**). Une ligne **cliquable** (`data-href`, `.group-row`) : survol **`accent-tint`** + **barre d'accent de 3 px** à gauche de la première cellule ; curseur main.
- **Tri** (`data-sortable`) : en-tête triable = curseur main + flèche **⇅** discrète (35 % d'opacité) ; trié = flèche **▲ / ▼** pleine ; une colonne à la fois ; les valeurs vides en dernier ; **tri sur la page affichée seulement**.
- **Groupe de paiements liés** : ligne mère avec **chevron** (pivote de 90°), fils en retrait de 40 px.
- **Mode liaison** : colonne de cases à cocher (36 px) ; actions de ligne grisées et inactives.
- **Total** : `tfoot`, ligne « Total » en 600 sur fond `#F3F3F3`, bordure haute accent.
- **Pied de carte** : « Showing a-b of N » à gauche (`--muted`), pager à droite (Previous · « Page x of y » · Next).
- **États vides** : voir 8.14.
- **Constat D1** : à 1440 **et** 1920 px la table des paiements fait **1596 px** dans une carte de **1308 px** → la colonne **Actions** est hors cadre.

### 8.7 Filtres – captures C11, C12, C13, C27, E07
- **Un formulaire de filtres par liste**, directement sous la barre d'outils de la carte, **sur une ligne** quand c'est possible. Libellé **au-dessus** du champ (0,72 rem capitales `--muted`), champ **36 px**, bordure accent, rayon 6.
- **Liste des paiements** (référence) : **ligne 1** = Clients (recherche + sélection multiple, 112 px) · Countries (idem) · **Status** + pastille « Without client » · **Currency received** + pastille « Without invoice amount » ; **ligne 2** = Payment date from · Payment date to · **boutons Filter / Reset / Link payments sur deux colonnes**.
- **Boutons** : **Filter** (principal) et **Reset** (secondaire) ; un bouton de mode (Link payments) en secondaire.
- **Sélection multiple** : une **boîte de recherche** au-dessus de la liste ; **un clic sur une option bascule** (désélection possible) ; les options choisies restent visibles pendant la frappe. **D8** : la couleur de sélection est celle du navigateur (gris), hors palette.
- **Résumé** (`.filter-summary`) : fond `#F3F3F3`, « **N results** » + **chips** retirables + « **Clear all** » à droite (souligné, `--muted`) quand il y a ≥ 2 filtres.
- **Règles** : filtres **conservés** d'une page à l'autre ; **pas de recherche en JS sur Entrée** (requête en base) ; pas de filtre superflu (le min / max de montant a été retiré « pour l'alignement ») ; dates en `yyyy-MM-dd`.

### 8.8 Formulaires – captures E15, C24, C40, S04
- **Carte** étroite (max 960 px) : en-tête (icône 40 px, h1, une phrase en `--muted`) → messages → corps → pied.
- **Corps** : lignes de grille `auto-fit` (1 champ = pleine largeur), écart 14 px. **Ordre des champs = ordre de la liste** correspondante.
- **Libellé** : 0,85 rem / 600 en encre ; **requis = astérisque `*` en encre** (jamais rouge) ; **facultatif = « Optional »** (0,75 rem / 400 `--muted`).
- **Champ** (`.form-control`, `.form-select`) : **38 px**, remplissage 7 × 11, bordure accent, rayon 6, 0,9 rem ; **focus** : bordure accent + anneau 3 px à 18 % (**D3**).
- **Montant + devise** sur **une ligne** (`input-group`, liste de devises 86 px) ; **USD proposée en premier**.
- **Aide** : 0,8 rem `--muted`, sous le champ ou sous la ligne (avec icône ⓘ). **Placeholders** explicites sur la sémantique (« Name or bank account number, as given by the bank »).
- **Erreur de champ** : texte 0,8 rem **en encre** sous le champ (**D5** : aucun signal visuel fort).
- **Pied** : « Cancel » (secondaire) puis « Save » (principal), alignés à droite ; **inversés et pleine largeur ≤ 576 px**.
- **Règles** : formulaire **compact et fluide** ; refus → formulaire réaffiché **avec la saisie** et la raison en haut ; la date se saisit **sans heure**.

### 8.9 Messages – captures C35 à C39, E02, E13, E21
Quatre sortes, **une seule apparence** (`.alert`) : **bordure 1 px + barre gauche 4 px** de la couleur du sens, **fond à 10 %**, **icône** (ajoutée par le CSS, 16 px, couleur du sens), **texte en encre** 0,88 rem, remplissage 10 × 14 (gauche 42 px), rayon 6.
| Sorte | Classe | Couleur / icône | Quand |
|---|---|---|---|
| Succès | `.alert-success` | vert / `check-circle-fill` | ce qui a été fait |
| Info | `.alert-info` | bleu / `info-circle-fill` | à savoir, rien à faire |
| Avertissement | `.alert-warning` | jaune / `exclamation-triangle-fill` | attention requise (NOT RESOLVED, matching bloqué) |
| Erreur | `.alert-danger` | rouge / `x-circle-fill` | refusé ou échoué, **rien n'a changé** |
- **Emplacement** : sous l'en-tête de page (message de page) ou **au-dessus des champs** d'un formulaire (`.form-alerts`) ; **dans** la popup pour un formulaire de popup.
- **Lien** : `.alert-link` encre 600, libellé « Open … » (ex. vers le paiement qui utilise déjà une GP).
- **Formats de texte** : « quoi : raison. que faire. » (chapitre 12).
- **Règles** : jamais `alert()` du navigateur ; un message par action ; pas de fermeture automatique.

### 8.10 Popups – captures C31 à C34, R09
- **Natives** `<dialog>` : largeur `min(640px, 100vw − 32px)` (**confirmation : 480 px**), bordure accent, rayon 6, ombre niveau 3, fond assombri `rgba(49,48,48,.4)`.
- **Structure** = carte de formulaire : en-tête (icône, titre), corps, pied.
- **Confirmation** (générée par le JS commun) : **titre et icône repris du bouton cliqué**, corps = « Question ? Conséquence. », pied « Cancel » + bouton de confirmation ; **bouton rouge** pour une suppression (`.btn-delete`), principal sinon ; **« Cancel » sélectionné par défaut** pour une suppression (Entrée annule) ; Échap ferme.
- **Popup de formulaire** (nouvelle GP invoice, aperçu de liaison) : erreurs **dans** la popup ; création sans quitter la page.
- **Règles** : une popup n'ouvre pas une autre popup ; l'action destructive n'est jamais la valeur par défaut.

### 8.11 Panneaux dépliables (`.panel`) – capture C29
`<details>` natif : résumé en **accent semi-gras** avec icône, **chevron** à droite qui pivote de 180° à l'ouverture ; ouvert : résumé sur fond `#F3F3F3` avec bordure basse. Corps 16 × 20. Sert aux actions secondaires de la vue d'un paiement (« Link a GP invoice », « New note »).

### 8.12 Pagination – capture C30
Pied de carte `#F3F3F3` : « **Showing a-b of N** » (`--muted`, 0,82 rem) à gauche ; à droite **Previous** · « **Page x of y** » · **Next** (boutons 96 × 32 px, désactivés aux extrémités, opacité 45 %). **10 lignes** par page de liste, **5** pour les sous-tableaux (GP invoice links, historique). Les filtres sont **conservés** d'une page à l'autre.

### 8.13 KPI et tuiles – captures C04, C05, C19
**Tuile KPI** (`.kpi-tile`) : fond blanc, bordure accent, rayon 6, ombre 1, remplissage 16 × 18.
1. **Libellé** (0,78 rem / 600 `--muted`) avec **icône accent** à gauche et, si utile, **ⓘ** à droite (`role="img"`, explication au survol et au clavier) ;
2. **Valeur** 1,6 rem / 600, chiffres **proportionnels** ;
3. **Légende** 0,8 rem `--muted` (précision, unité, périmètre) ;
4. **Lien** « Open … → » en bas à gauche quand une liste correspond.
Grille de **4 colonnes** (2 ≤ 992 px, 1 ≤ 576 px) ; **hauteurs égales** (le lien est poussé en bas).
**Tuile de matching** (`.viz-tile`) : fond `#F3F3F3`, bordure `--border-soft`, rayon 6, libellé 0,75 rem / 600 `--muted`, valeur 1,3 rem / 600 ; une valeur **texte** (statut, « No invoice amount yet ») passe en 0,95 rem.
- **Règle** : un chiffre n'apparaît **qu'une fois** ; pas de KPI sans définition claire (info-bulle sinon).

### 8.14 États vides et pages d'erreur – captures C41, E29, E30
- **État vide** (`.empty-state`) : centré, remplissage 40 × 20, **icône 2,2 rem `--muted`**, titre 1 rem / 600 encre, texte `--muted`. Textes : « No X yet » (rien n'existe) / « No X match your filters. » (filtre sans résultat) / « No payment in this period. ».
- **Page d'erreur** : conteneur étroit, une carte avec état vide : icône de sens propre à chaque code, **titre**, **raison** (« … not found: it does not exist or has been deleted. »), bouton « Back to … ». **Jamais** de texte technique.

### 8.15 Barre de recherche à suggestions (`.combobox`) – captures C25, C26, S10
Sert à **choisir un seul enregistrement** dans un formulaire (une GP invoice) ; **ce n'est pas un filtre**.
- **Barre** : champ standard (38 px) ; la **liste** s'ouvre dessous (position absolue, `z-index` 20, hauteur max. 264 px, bordure accent, rayon 6, ombre niveau 2, remplissage 4 px) ; éléments 8 × 10, rayon 4, 0,88 rem.
- **États** : élément survolé ou **actif au clavier** = fond `accent-tint` ; élément choisi = 600 ; « aucun résultat » en `--muted`.
- **Comportement** : taper filtre ; **clic ou flèches + Entrée** met la **GP choisie dans la barre elle-même** ; retaper **oublie** le choix ; du texte sans choix est refusé (« GP invoice not chosen: click one in the list. ») ; Échap ferme.
- **Carte de formulaire** qui contient une barre : `overflow: visible` (la liste peut dépasser), pied aux coins arrondis conservés.

### 8.16 Import : sélecteur de fichier – captures C28, E18, E19, S11
`.import-file` : **faux bouton** de 38 px (le champ réel est masqué), bordure accent, texte `--muted` 600, nom du fichier choisi (tronqué) ; survol/focus : bordure accent, fond `#F3F3F3`. **Preview** et **Import** sont toujours visibles, **grisés tant qu'aucun fichier n'est choisi**. Un **second « Import »** se trouve à côté de « Preview » (après l'aperçu). **D9** : le formulaire de paiement utilise encore le champ de fichier **natif** (hors thème).

### 8.17 Audit – captures C42, E27
Liste avec filtres comme les autres. Un bouton **« + »** (carré 24 px) déplie le **détail sous sa ligne** (plusieurs lignes peuvent rester ouvertes) : ligne ouverte et détail en `accent-tint` avec **barre d'accent** ; détail = phrase de résumé + valeurs avant / après dans un bloc `<pre>` (0,8 rem, bordure `--border-soft`, défilement vertical 360 px). Badges SUCCESS / FAILURE : vert / rouge.

---

## 9. Graphiques (dataviz)

### 9.1 Principes
- Un graphique **répond à une question** posée dans son titre (« Payments per client », « Share of payments per matching status »). Pas de graphique décoratif.
- **Toujours une vue tableau jumelle** : bouton `Table view` / `Chart view` (`.view-toggle`) ; les valeurs exactes sont dans le tableau, le graphique sert à la forme. Chaque `<canvas>` porte `role="img"` et un `aria-label` qui renvoie vers le tableau.
- **Une seule échelle** par graphique (jamais de double axe). **Pas de 3D, pas d'ombre, pas de dégradé.**
- Bibliothèque : **Chart.js 4.4.7** ; les couleurs sont **lues dans le CSS** (bordure des badges / variables) : le graphique ne définit aucune couleur à part.
- L'animation (300 ms) est **désactivée** si l'utilisateur demande « réduire les animations ».

### 9.2 Choix de la forme
| Question | Forme | Dans l'application |
|---|---|---|
| Quelle part de chaque statut ? (≤ 5 catégories fixes) | **Camembert / anneau** + tableau | Matching status |
| Quels clients pèsent le plus ? (classement) | **Barres horizontales**, une couleur, tri décroissant | Top clients |
| Comment évolue le volume ? (temps) | **Colonnes** verticales par jour, une couleur | Payments per day |
| Un chiffre clé | **Pas de graphique** : tuile KPI | 8 KPI |

### 9.3 Spécifications
| Élément | Règle |
|---|---|
| Couleurs | Série unique `#608BA6` ; statuts = échelle du chapitre 3.5 ; **jamais** de couleur de texte égale à la série (texte en encre) |
| Grille | `#E6E6E6` (12 % encre), axes en `--muted`, **pas de cadre** |
| Barres | fines, **coin de 4 px** côté valeur, ancrées sur la ligne de base |
| Légende | pour ≥ 2 séries : toujours présente ; pour une seule : le titre suffit |
| Étiquettes | sélectives (jamais un chiffre sur chaque point) ; valeur exacte dans l'**info-bulle** au survol |
| Info-bulle | fond encre, texte blanc, nom + valeur ; une seule à la fois |
| Hauteur | carte de `chart-wrap` à hauteur fixe pour que les deux cartes du dashboard soient égales |
| Valeurs vides | un graphique sans donnée affiche l'**état vide** (8.14), jamais un axe vide |

### 9.4 Recommandations **[À valider]** (D15)
- Le camembert « Matching status » repose sur **5 couleurs de sens** qui se distinguent surtout par la teinte : ajouter une **bordure blanche de 2 px** entre secteurs et un **libellé direct** sur chaque secteur ≥ 8 % (aujourd'hui seule la légende identifie), pour les lecteurs daltoniens.
- Exposer, à côté de chaque graphique, le **bouton « Table view »** déjà présent comme alternative accessible (conserver, c'est une bonne pratique à garder).
- Valider toute future palette multi-séries avec le script du skill `dataviz` (écart CVD ≥ 8) **avant** de l'ajouter ici.

---

## 10. Responsive

### 10.1 Points de rupture **[En place]** (desktop d'abord)
| Rupture | Effet |
|---|---|
| **≤ 992 px** | KPI sur 2 colonnes ; `top-grid` et cartes jumelles sur 1 colonne |
| **≤ 768 px** | Marges 14 px ; marge de page 18 / 30 px ; logo 148 px ; titre de page 1,25 rem ; la navigation passe à la ligne ; tableaux défilent horizontalement dans leur carte |
| **≤ 576 px** | KPI sur 1 colonne ; titre de formulaire 1,2 rem ; pied de formulaire **pleine largeur et inversé** (Save au-dessus de Cancel) ; popups `100vw − 32 px` |

### 10.2 Règles
1. **Desktop d'abord** : l'usage nominal est un poste fixe 1440 – 1920 px ; le mobile est une **consultation**, pas une saisie intensive.
2. Un tableau **ne se transforme pas en cartes** : il défile **dans** sa carte (`table-responsive`).
3. Cibles tactiles ≥ 36 px de haut pour les champs, 32 px pour les boutons d'action de ligne (**[À valider]** 40 px sur tactile).
4. Aucune information n'existe **uniquement** au survol (voir 11.4).

### 10.3 Constats responsive (rendus à 768 et 390 px)
- La structure tient : pas de débordement de la page, formulaires et KPI s'empilent correctement.
- **D11** : sur mobile, les boutons de l'en-tête de page (« Import », « New payment ») restent à leur largeur naturelle, alignés à droite ou à la ligne ; **[À valider]** : pleine largeur sous 576 px, comme les pieds de formulaire.
- **D1** reste vrai sur mobile par construction (défilement horizontal) mais devient **normal** : un tableau de 1596 px sur 390 px défile, c'est attendu ; c'est sur **desktop** que c'est un défaut.

---

## 11. Accessibilité

Cible **[À valider]** : **WCAG 2.2 niveau AA**. État actuel mesuré ci-dessous.

### 11.1 Ce qui est déjà bon **[En place]**
- Langue de page déclarée, titres hiérarchisés (un `h1` par page, `h2` de carte).
- Messages : `role="alert"` (erreur) et `role="status"` (succès) → annoncés par les lecteurs d'écran.
- Graphiques : `role="img"` + `aria-label` + **vue tableau** équivalente.
- ⓘ des KPI : `role="img"` + `aria-label` complet.
- Popups natives `<dialog>` : focus piégé et Échap gérés par le navigateur ; « Cancel » par défaut pour une suppression.
- Animations : graphiques respectent `prefers-reduced-motion`.
- Le sens d'un statut n'est **jamais** porté par la seule couleur (icône + libellé).
- Navigation au clavier dans la barre à suggestions (flèches, Entrée, Échap).

### 11.2 Écarts à corriger **[À valider]**
| Réf. | Écart | Critère | Gravité |
|---|---|---|---|
| **D2** | Texte secondaire, liens, libellés et bouton principal (blanc / accent) à **3,66 : 1** (3,30 sur `#F3F3F3`) | 1.4.3 Contraste | **Élevée** |
| **D3** | Anneau de focus à **1,22 : 1** : le focus clavier est quasi invisible sur les champs, boutons et pastilles | 2.4.7 / 2.4.13, 1.4.11 | **Élevée** |
| **D4** | Micro-libellés **11,5 px** en `--muted` (3,3 : 1 sur fond gris) | 1.4.3, 1.4.4 | Moyenne |
| **D5** | Erreur de champ : texte seul, sans icône ni bordure rouge | 1.4.1 / 3.3.1 | Moyenne |
| D17 | Aucun état « page courante » dans la navigation | 2.4.8 | Faible |
| — | `prefers-reduced-motion` non pris en compte par les transitions CSS (150 ms) | 2.3.3 | Faible |
| — | Pas de lien d'évitement (« Skip to content ») | 2.4.1 | Moyenne |
| — | Info-bulles natives (`title`) : inaccessibles au tactile | 1.4.13 | Faible |

### 11.3 Correctif de focus proposé (D3)
Remplacer l'anneau pâle par un anneau **plein, visible sur fond clair comme sur l'accent** :
`outline: 2px solid #313030; outline-offset: 2px;` (encre/blanc 13,16 : 1) ; pour les champs : bordure encre + même outline. Un seul style de focus pour **tous** les composants interactifs.

### 11.4 Règles permanentes
1. Un élément interactif = **élément natif** (`button`, `a`, `label`/`input`, `details`, `dialog`).
2. Toute icône seule porte un `aria-label` ; toute icône de contenu a `aria-hidden="true"`.
3. Une information au survol a **aussi** un équivalent au focus ; sinon elle est dupliquée en texte visible.
4. L'ordre du DOM = l'ordre visuel = l'ordre de tabulation.
5. Pas de couleur seule, pas de texte < 12 px, pas de contraste texte < 4,5 : 1.
6. Chaque nouvel écran passe la liste du chapitre 18.

---

## 12. Messages et micro-copie

### 12.1 Voix
Anglais, phrases complètes terminées par un point, **voix active**, sans « Please », sans point d'exclamation, sans jargon technique.

### 12.2 Formats
| Sorte | Format | Exemple |
|---|---|---|
| Succès | « *Objet* *verbe au passé*. » | « Client Acme created. » |
| Info | « *Fait.* *Suite éventuelle.* » | « No change: the values are the same. » |
| Avertissement | « *Quoi* : *raison*. *Que faire*. » | « Matching stopped: 2 GP invoices exceed the invoice amount. Edit one of them. » |
| Erreur | « *Quoi n'a pas été fait* : *raison*. *Que faire*. » | « Payment not saved: the currency is required. Choose one. » |
| Confirmation | « *Question* ? *Conséquence*. » | « Delete this note? It cannot be restored. » |
| Champ | « *Raison courte*. » | « Enter a positive amount. » |
| État vide | « No *X* yet » / « No *X* match your filters. » | « No client match your filters. » |

### 12.3 Libellés fixes
| Contexte | Libellé |
|---|---|
| Création | **New** *objet* (« New payment ») |
| Liens vers une liste | **Open** *objet* (« Open payments ») → flèche |
| Retour | **Back** ou **Back to** *liste* |
| Annulation / validation d'un formulaire | **Cancel** / **Save** |
| Suppression | **Delete** ; popup « Delete *objet* ? » avec bouton **Delete** |
| Valeurs absentes | None · Not provided · No description · Not assigned |
| Statuts | CAPITALES, mêmes mots dans la base, l'écran et la documentation |

### 12.4 Règles
- **Un message nomme l'objet** (jamais « Done »).
- Jamais de message technique (SQL, pile d'appels, nom de classe) : le serveur traduit en raison métier.
- Le même message dit la même chose partout : il vit **à un seul endroit** (`Flash`, gestionnaire d'exceptions).
- Les montants sont formatés `1,234.56` avec la devise ; les dates `yyyy-MM-dd`.

---

## 13. Interaction et mouvement

| Interaction | Comportement | Durée |
|---|---|---|
| Survol d'un bouton / lien / ligne | changement de fond ou de couleur | 150 ms |
| Chevron de panneau / de groupe | rotation | 150 ms |
| Ouverture d'une popup | affichage immédiat, fond assombri | 0 |
| Graphiques | animation d'entrée | 300 ms (0 si « réduire les animations ») |
| Tri d'un tableau | immédiat, sans animation | 0 |
| Soumission de filtre | rechargement de la page (requête en base) | — |

**Règles** : pas d'animation décorative ni de défilement automatique ; le retour d'une action est un **message** (pas une animation) ; un état de chargement long **n'existe pas** aujourd'hui (voir D18 : aucun indicateur lors d'un import volumineux, **[À valider]** : désactiver le bouton et afficher « Importing… » à la soumission).

Raccourcis clavier : **Échap** ferme une popup ou une liste de suggestions ; **Entrée** valide un formulaire, mais ne lance pas une recherche JS ; **flèches** dans les suggestions. Rien d'autre.

---

## 14. Gabarits de page

Toutes les pages partagent le même squelette ; seule la zone « contenu » change.

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ ▓ NAV (#313030) : logo · liens · utilisateur · Change my password · Log out  │ 54 px
├──────────────────────────────────────────────────────────────────────────────┤
│  🏠 Home › Payments                                         (fil d'Ariane)   │
│  [▣] Payment list                                       [Import] [New …]    │ en-tête
│      Une phrase qui explique la page (--muted)                               │
│  ┌ message (alert) ─────────────────────────────────────────────────────┐   │
│  ┌ CARTE ───────────────────────────────────────────────────────────────┐   │
│  │ barre d'outils #F3F3F3 : ▣ Titre                        [N] compteur  │   │
│  ├───────────────────────────────────────────────────────────────────────┤   │
│  │ filtres : libellé / champ · … · [Filter] [Reset]                      │   │
│  │ résumé  : N results · [chip ×] [chip ×]                  Clear all    │   │
│  ├───────────────────────────────────────────────────────────────────────┤   │
│  │ EN-TÊTE DE TABLEAU                                                    │   │
│  │ lignes … (statut en badge · montants à droite · actions en dernier)   │   │
│  ├───────────────────────────────────────────────────────────────────────┤   │
│  │ Showing 1-10 of 42                         [Previous] Page 1/5 [Next] │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│  Invoice Manager © 2026                                                      │
└──────────────────────────────────────────────────────────────────────────────┘
```

| Gabarit | Pages | Particularités | Captures |
|---|---|---|---|
| **Liste** | paiements, clients, GP invoices, devises, utilisateurs, audit | carte unique : barre d'outils → filtres → résumé → tableau → pied | E06 – E10 |
| **Formulaire** | création / modification (paiement, client, GP, devise, utilisateur), mot de passe | conteneur étroit 960 px, carte `form-card` | E15 – E17 |
| **Vue détail** | vue d'un paiement | tuiles de matching, deux cartes jumelles, panneaux dépliables, tableaux compacts à 5 lignes | E11 – E14 |
| **Dashboard** | tableau de bord | filtres de période, 2 rangées de 4 KPI, 3 cartes graphiques avec bascule tableau / graphique | E03 – E05 |
| **Import** | import de paiements | carte étroite, sélecteur de fichier, Preview / Import, tableau d'aperçu | E18 – E20 |
| **Connexion** | login | carte de 420 px centrée, logo | E01 |
| **Erreur** | 400, 403, 404, 405, 413, 500 (+ 4xx / 5xx génériques) | carte avec état vide de sens | E29, E30 |

**Ordre vertical constant** : fil d'Ariane → en-tête → messages → contenu → pied de page. Une page **n'invente pas** un autre ordre.

---

## 15. À faire / à ne pas faire

| ✅ À faire | ❌ À ne pas faire |
|---|---|
| Prendre une couleur dans un **token** | Écrire un hex dans un gabarit ou dans le JS |
| Un statut = **bordure + fond 12 % + icône + libellé en encre** | Colorier le mot du statut ; un statut sans icône |
| Un bouton plein par zone | Deux boutons pleins côte à côte |
| Aligner les colonnes de filtres sur la grille | Un champ « décalé » pour gagner de la place |
| Libellé au-dessus du champ | Placeholder à la place du libellé |
| « Open payments → » pour aller à une liste | « Go to », « See all », « Click here » |
| Un message « quoi : raison. que faire. » | « Error », « An error occurred », une trace technique |
| Valeur absente en italique `--muted` (« None ») | Cellule vide, tiret, « null », « N/A » |
| Texte et chiffres en **encre** | Texte en accent ou en couleur de statut |
| Icône **+ libellé** | Icône seule sans `aria-label` |
| Un chiffre affiché **une fois** | Le même total dans deux tuiles |
| Un mot = un sens dans toute l'appli | Deux libellés pour la même action |
| Montants à droite, devise à largeur fixe | Montants centrés ou à largeur variable |
| Dates `yyyy-MM-dd` | Dates localisées différentes selon l'écran |
| Garder la saisie quand une erreur survient | Vider le formulaire |
| Mettre à jour la charte **en même temps** que le CSS | Un composant nouveau sans entrée dans la charte |

---

## 16. Mise en œuvre (pour les développeurs)

### 16.1 Où vit quoi
| Fichier | Contenu | Règle |
|---|---|---|
| `static/css/app.css` | **Tout** le CSS (tokens, composants, responsive) | jamais de CSS dans un gabarit |
| `static/js/app.js` | **Tout** le JS (tri, popups, filtres, graphiques) | jamais de JS dans un gabarit |
| `templates/fragments/` | messages, pied de page, navigation | un fragment par motif répété |
| Bootstrap 5.3.3 | **CSS seulement** (pas de JS) | les composants sont surchargés par `app.css` |
| Bootstrap Icons 1.11.3 | police d'icônes | codes de point en CSS pour statuts, alertes et tri |
| Chart.js 4.4.7 | graphiques | couleurs lues dans le CSS |

### 16.2 Tokens (bloc `:root`)
```css
:root {
  --bg: #F3F3F3;            --surface: #FFFFFF;        --surface-alt: #F3F3F3;
  --border: #608BA6;        --border-soft: #F3F3F3;
  --ink: #313030;           --muted: #608BA6;
  --accent: #608BA6;        --accent-hover: #313030;   --accent-tint: rgba(96,139,166,.14);
  --status-done: #0ca30c;   --status-progress: #608BA6; --status-waiting: #fab219;
  --status-problem: #d03b3b; --status-none: #898781;
  --chart-grid: rgba(49,48,48,.12);
  --focus-ring: 0 0 0 3px rgba(96,139,166,.18);
  --nav-bg: #313030;
  --radius: 6px;            --radius-badge: 4px;
  --shadow: 0 1px 2px rgba(49,48,48,.06);
  --pad-x: 20px;            --control-height: 36px;    --btn-action-width: 128px;
}
```

### 16.3 Ajouter un composant : méthode
1. Vérifier qu'aucun composant existant ne convient (chapitre 8).
2. Partir des **tokens** ; aucune valeur en dur.
3. Écrire le CSS **dans `app.css`**, regroupé avec ses voisins, avec la même nomenclature (`.bloc`, `.bloc-element`, `.is-etat`).
4. Gérer les **4 états** : repos, survol, focus (visible !), désactivé ; puis **vide** et **erreur** si applicable.
5. Vérifier à **1440, 768 et 390 px**.
6. Documenter dans ce fichier (section 8) **et** photographier (`reference/`).

### 16.4 Nommage des classes
`.composant` · `.composant-partie` · `.is-etat` (`is-sortable`, `is-open`, `is-text`) · `.btn-variante` · `data-*` pour le comportement (`data-sortable`, `data-href`, `data-status`, `data-view`). Pas de classe qui décrit l'apparence (`.red`, `.big`).

---

## 17. Revue de design : constats

Revue réalisée **comme une designer senior** : on regarde ce qui trahit le système (incohérence), gêne l'usage (défaut) ou exclut (accessibilité). **Aucun de ces points n'est implémenté** ; chacun attend ta décision.

Gravité : 🔴 élevée · 🟠 moyenne · 🟡 faible. Effort : S (< 1 h) · M (≈ 1 demi-journée) · L (plusieurs jours).

| Réf. | Gravité | Constat | Preuve | Recommandation | Effort |
|---|---|---|---|---|---|
| **D1** | 🔴 | **La colonne Actions de la liste des paiements sort de la carte** : la table fait **1596 px** dans un conteneur de **1308 px** (mesuré à 1440 **et** à 1920 px). Les boutons « View / Edit / Delete » (3 × 128 px) ne sont visibles qu'en faisant défiler horizontalement. La liste des GP invoices tient | mesure + rendu ; capture **E10** | Réduire les actions à des **boutons-icônes 32 × 32** avec info-bulle, ou un menu « ⋯ » ; ou ne garder que « View » et mettre Edit / Delete dans la vue. Réduire aussi les colonnes les plus larges | M |
| **D2** | 🔴 | **Contraste insuffisant de l'accent** : texte secondaire, liens, libellés et bouton principal à 3,66 : 1 (3,30 sur gris) | calcul WCAG (3.8) | Créer `--accent-strong #4D6F85` (5,35 : 1) pour tout texte et le fond du bouton principal ; garder `#608BA6` pour bordures et icônes | S |
| **D3** | 🔴 | **Focus clavier quasi invisible** (anneau 1,22 : 1) | calcul ; captures **S04**, **S05** | Outline plein encre 2 px + offset 2 px, partout (11.3) | S |
| **D4** | 🟠 | **Micro-libellés à 11,5 px** en capitales `--muted` : petits et peu contrastés | calcul | Passer à 12 px, couleur `--accent-strong`, ou encre à 70 % | S |
| **D5** | 🟠 | **Erreur de champ trop discrète** : texte encre sous le champ, rien d'autre | lecture CSS ; capture **C40** | Bordure rouge du champ + icône `exclamation-circle` + `aria-describedby` | S |
| **D6** | 🟡 | **Carré d'icône du titre invisible** : `.title-icon` a le fond de la page (`#F3F3F3`) | rendu ; capture **C03** | Fond blanc + bordure `accent-tint` (ou retirer le carré) | S |
| **D7** | 🟡 | **Liste clé / valeur trop large** : sur 1300 px, libellé et valeur sont à 800 px l'un de l'autre, l'œil perd la ligne | rendu ; capture **C20** | Largeur max. 560 px, ou deux colonnes `dt` fixe 200 px, `dd` à gauche | S |
| **D8** | 🟠 | **Couleur de sélection du navigateur** (gris) dans les listes à sélection multiple : hors palette | rendu ; capture **C26** | Style d'option sélectionnée en `accent-tint` + coche | S |
| **D9** | 🟠 | **Sélecteur de fichier natif** (formulaire de paiement) alors que l'import a son faux bouton thémé | lecture ; capture **C28** | Réutiliser `.import-file` | S |
| **D10** | 🟡 | **Listes déroulantes natives** (`select`) : la flèche et la liste ouverte ne sont pas thémées | rendu ; capture **C24** | Acceptable ; documenter. Pour plus de cohérence, remplacer par la barre à suggestions seulement là où les listes sont longues | — |
| **D11** | 🟡 | **Boutons d'en-tête non pleine largeur sur mobile** | rendu 390 px ; capture **R05** | Pleine largeur sous 576 px | S |
| **D12** | 🟡 | **Titres de page incohérents** : certains « Payment list », d'autres « Payments », « New payment », « Create GP invoice » | lecture des gabarits | Règle : liste = nom pluriel (« Payments »), formulaire = « New … » / « Edit … », vue = identifiant | S |
| **D13** | 🟡 | **Logo en PNG seul**, sans SVG ni version monochrome ; couleur de marque proche de l'accent | fichier | Obtenir le SVG et la charte de marque | — |
| **D14** | 🟡 | **Valeurs non tokenisées** : espacements (5, 9, 11, 18 px), `z-index`, durées, ombres 2 et 3, couleurs de survol des boutons | lecture CSS | Ajouter `--space-*`, `--z-*`, `--shadow-2/3`, `--duration` | M |
| **D15** | 🟠 | **Camembert distingué par la teinte seulement** (daltonisme) | 9.4 | Bordure blanche, libellés directs, ou barres | S |
| **D16** | 🟡 | **Inter chargé depuis Google Fonts** : dépendance réseau et transfert de données | lecture | Auto-héberger les deux graisses (woff2) | S |
| **D17** | 🟡 | **Pas d'état « page courante »** dans la navigation | lecture ; capture **C01** | Teinte + soulignement 2 px du lien courant (`aria-current="page"`) | S |
| **D18** | 🟡 | **Pas de retour pendant un import long** | lecture | Désactiver le bouton et afficher « Importing… » | S |
| **D19** | 🟡 | **Pas de lien d'évitement**, pas de feuille d'impression, pas de mode sombre | lecture | Lien d'évitement (S) ; impression : à décider selon besoin ; mode sombre : **non recommandé** tant que la palette est imposée | S |

### 17.1 Plan proposé (par ordre de valeur)
1. **Lot A – accessibilité (S, 1 journée)** : D2, D3, D4, D5, D17, lien d'évitement. Tout dans `app.css` ; un seul nouveau token. Gain : conformité AA.
2. **Lot B – confort (M)** : **D1** (visible tout de suite, tous les jours), D6, D7, D8, D9, D11, D12.
3. **Lot C – industrialisation (M)** : D14, D15, D16, D18.
4. **Hors périmètre technique** : D13 (marque).

> **Décision à prendre en premier** : le **bouton principal** et le **texte secondaire** peuvent-ils passer à `#4D6F85` ? Les quatre couleurs de base étant imposées, je n'ai rien changé : je ne le fais que sur ton accord.

---

## 18. Gouvernance et liste de contrôle

### 18.1 Qui décide
- **Les 4 couleurs de base et le logo** : décidés par l'utilisateur, non modifiables sans accord.
- **Tout le reste** (composants, espacements, libellés) : proposé, validé par l'utilisateur, puis inscrit ici **et** dans `app.css` dans le **même changement**.
- En cas de conflit entre ce document et `app.css`, **`app.css` fait foi** ; corriger ce document.

### 18.2 Liste de contrôle d'un nouvel écran (à cocher avant de livrer)
- [ ] Gabarit du chapitre 14 respecté (fil d'Ariane → en-tête → messages → contenu → pied).
- [ ] Aucune couleur, taille ou espacement en dur : tout vient de `app.css`.
- [ ] Composants existants réutilisés (chapitre 8) ; aucun doublon.
- [ ] Un seul bouton plein ; ordre Cancel puis Save ; libellés du 12.3.
- [ ] Statuts : couleur + icône + libellé en capitales, texte en encre.
- [ ] Montants à droite, badge de devise de largeur fixe ; valeurs absentes en italique.
- [ ] Filtres alignés sur la grille ; libellés au-dessus ; filtres conservés à la pagination.
- [ ] Messages au format « quoi : raison. que faire. » ; popup de confirmation pour toute suppression.
- [ ] États : vide, erreur, désactivé, **focus visible**.
- [ ] Contraste du texte ≥ 4,5 : 1 ; aucune information par la seule couleur.
- [ ] Vérifié à **1440, 768, 390 px** ; aucun débordement hors carte (cf. D1).
- [ ] Clavier : tab, Entrée, Échap ; ordre logique.
- [ ] Capture ajoutée dans `reference/` ; charte mise à jour.

### 18.3 Quand mettre à jour la charte
Nouveau composant · nouvelle icône · nouveau statut · nouveau token · changement de libellé fixe · résolution d'un constat Dxx (le marquer **[En place]** et supprimer la ligne du tableau 17).

---

## 19. Annexes

### 19.1 Glossaire
| Terme | Sens |
|---|---|
| **Token** | variable CSS (`--accent`) qui porte une valeur du système |
| **Teinte** | couleur de sens à faible opacité (10 – 14 %) pour un fond |
| **Badge** | petite étiquette à bordure portant un statut ou une valeur |
| **Chip** | pastille retirable (filtre actif) |
| **Pastille à bascule** | bouton à deux états (`toggle-chip`) |
| **KPI** | indicateur clé affiché en tuile |
| **Carte** | conteneur blanc bordé qui regroupe un sujet |
| **Combobox** | champ de recherche qui propose une liste d'éléments à choisir |
| **GP invoice** | facture liée à un ou plusieurs paiements |
| **Matching** | rapprochement paiement ↔ GP invoices |

### 19.2 Inventaire des fichiers de ce dossier
| Chemin | Contenu |
|---|---|
| `CHARTE GRAPHIQUE.md` | ce document |
| `assets/images/datamine-logo.png` | logo (fond sombre uniquement) |
| `assets/icons/*.svg` | 67 icônes Bootstrap Icons utilisées |
| `assets/palette.svg` | planche des couleurs |
| `assets/statuts-et-messages.svg` | planche des statuts, badges, pastilles, messages, boutons |
| `assets/README.md` | inventaire détaillé des icônes, licences, règles |
| `reference/LISTE DES CAPTURES.md` | **protocole + 98 captures à réaliser** |
| `reference/01-ecrans/` · `02-composants/` · `03-etats/` · `04-responsive/` | destination des captures (vides tant qu'elles ne sont pas prises) |

### 19.3 Index des captures de référence
Détail complet (où aller, quoi préparer, quoi cadrer) dans `reference/LISTE DES CAPTURES.md`.

| Code | Fichier | Prio | Charte |
|---|---|---|---|
| E01 | `reference/01-ecrans/E01-login.png` | ★★★ | §15.5 |
| E02 | `reference/01-ecrans/E02-login-erreur.png` | ★★ | §8.9 |
| E03 | `reference/01-ecrans/E03-dashboard-mois.png` | ★★★ | §11, §15.4 |
| E04 | `reference/01-ecrans/E04-dashboard-tableaux.png` | ★★ | §11.6 |
| E05 | `reference/01-ecrans/E05-dashboard-periode-vide.png` | ★★ | §11.8 |
| E06 | `reference/01-ecrans/E06-liste-paiements.png` | ★★★ | §8.6, §8.7, §15.1 |
| E07 | `reference/01-ecrans/E07-liste-paiements-filtres.png` | ★★★ | §8.7 |
| E08 | `reference/01-ecrans/E08-liste-paiements-groupe.png` | ★★ | §8.6 |
| E09 | `reference/01-ecrans/E09-liste-paiements-liaison.png` | ★★ | §8.6, §9 |
| E10 | `reference/01-ecrans/E10-liste-paiements-actions.png` | ★★★ | §17 (D1) |
| E11 | `reference/01-ecrans/E11-vue-paiement-partial.png` | ★★★ | §15.3 |
| E12 | `reference/01-ecrans/E12-vue-paiement-groupe.png` | ★★ | §15.3 |
| E13 | `reference/01-ecrans/E13-vue-paiement-not-resolved.png` | ★★ | §8.9 |
| E14 | `reference/01-ecrans/E14-vue-paiement-sans-invoice.png` | ★★ | §8.9 |
| E15 | `reference/01-ecrans/E15-formulaire-paiement-nouveau.png` | ★★★ | §8.8, §15.2 |
| E16 | `reference/01-ecrans/E16-formulaire-paiement-edition.png` | ★★ | §8.8 |
| E17 | `reference/01-ecrans/E17-formulaire-paiement-erreur.png` | ★★ | §8.9 |
| E18 | `reference/01-ecrans/E18-import-vide.png` | ★★ | §8.16 |
| E19 | `reference/01-ecrans/E19-import-apercu.png` | ★★ | §8.16 |
| E20 | `reference/01-ecrans/E20-liste-gp.png` | ★★★ | §8.6 |
| E21 | `reference/01-ecrans/E21-formulaire-gp-valide.png` | ★★ | §8.9 |
| E22 | `reference/01-ecrans/E22-liste-clients.png` | ★★ | §8.6 |
| E23 | `reference/01-ecrans/E23-formulaire-client.png` | ★ | §8.8 |
| E24 | `reference/01-ecrans/E24-liste-devises.png` | ★ | §8.6 |
| E25 | `reference/01-ecrans/E25-liste-utilisateurs.png` | ★★ | §8.6 |
| E26 | `reference/01-ecrans/E26-formulaire-utilisateur.png` | ★ | §8.8 |
| E27 | `reference/01-ecrans/E27-audit.png` | ★★ | §8.17 |
| E28 | `reference/01-ecrans/E28-mot-de-passe.png` | ★ | §8.8 |
| E29 | `reference/01-ecrans/E29-erreur-404.png` | ★★ | §8.14 |
| E30 | `reference/01-ecrans/E30-erreur-403.png` | ★★ | §8.14 |
| C01 | `reference/02-composants/C01-navbar-admin.png` | ★★★ | §8.1 |
| C02 | `reference/02-composants/C02-navbar-membre.png` | ★ | §8.1 |
| C03 | `reference/02-composants/C03-en-tete-page.png` | ★★★ | §8.2 |
| C04 | `reference/02-composants/C04-kpi-tuile-aide.png` | ★★★ | §8.13 |
| C05 | `reference/02-composants/C05-kpi-grille.png` | ★★ | §8.13 |
| C06 | `reference/02-composants/C06-graphique-camembert.png` | ★★★ | §11.3 |
| C07 | `reference/02-composants/C07-graphique-barres.png` | ★★ | §11.3 |
| C08 | `reference/02-composants/C08-graphique-colonnes.png` | ★★ | §11.3 |
| C09 | `reference/02-composants/C09-tableau-jumeau.png` | ★★ | §11.6 |
| C10 | `reference/02-composants/C10-periode-dashboard.png` | ★★ | §11.2 |
| C11 | `reference/02-composants/C11-filtres-paiements.png` | ★★★ | §8.7 |
| C12 | `reference/02-composants/C12-pastilles-bascule.png` | ★★★ | §8.5 |
| C13 | `reference/02-composants/C13-chips-filtres-actifs.png` | ★★★ | §8.7 |
| C14 | `reference/02-composants/C14-tableau-entete-tri.png` | ★★ | §8.6 |
| C15 | `reference/02-composants/C15-colonnes-montants.png` | ★★★ | §10.1 |
| C16 | `reference/02-composants/C16-badges-statut-paiement.png` | ★★★ | §3.5 |
| C17 | `reference/02-composants/C17-badges-statut-autres.png` | ★★ | §3.5 |
| C18 | `reference/02-composants/C18-puces-gp.png` | ★★ | §3.6 |
| C19 | `reference/02-composants/C19-tuiles-matching.png` | ★★★ | §8.13 |
| C20 | `reference/02-composants/C20-liste-cle-valeur.png` | ★★ | §8.3, §17 (D7) |
| C21 | `reference/02-composants/C21-boutons-action.png` | ★★★ | §8.4 |
| C22 | `reference/02-composants/C22-boutons-en-tete.png` | ★★ | §8.4 |
| C23 | `reference/02-composants/C23-boutons-formulaire.png` | ★★ | §8.4 |
| C24 | `reference/02-composants/C24-champs-formulaire.png` | ★★★ | §8.8 |
| C25 | `reference/02-composants/C25-recherche-gp-ouverte.png` | ★★★ | §8.15 |
| C26 | `reference/02-composants/C26-recherche-gp-choix.png` | ★★★ | §8.15 |
| C27 | `reference/02-composants/C27-selection-multiple.png` | ★★ | §8.7, §17 (D8) |
| C28 | `reference/02-composants/C28-selecteur-fichier.png` | ★★ | §8.16, §17 (D9) |
| C29 | `reference/02-composants/C29-panneaux-depliables.png` | ★★ | §8.11 |
| C30 | `reference/02-composants/C30-pagination.png` | ★★ | §8.12 |
| C31 | `reference/02-composants/C31-popup-suppression.png` | ★★★ | §8.10 |
| C32 | `reference/02-composants/C32-popup-validation.png` | ★★ | §8.10 |
| C33 | `reference/02-composants/C33-popup-nouvelle-gp.png` | ★★ | §8.10 |
| C34 | `reference/02-composants/C34-popup-liaison.png` | ★★ | §8.10 |
| C35 | `reference/02-composants/C35-message-succes.png` | ★★★ | §8.9 |
| C36 | `reference/02-composants/C36-message-erreur.png` | ★★★ | §8.9 |
| C37 | `reference/02-composants/C37-message-erreur-lien.png` | ★★ | §8.9 |
| C38 | `reference/02-composants/C38-bandeau-avertissement.png` | ★★ | §8.9 |
| C39 | `reference/02-composants/C39-bandeau-info.png` | ★★ | §8.9 |
| C40 | `reference/02-composants/C40-erreur-champ.png` | ★★ | §8.8, §17 (D5) |
| C41 | `reference/02-composants/C41-etat-vide.png` | ★★ | §8.14 |
| C42 | `reference/02-composants/C42-ligne-audit-detail.png` | ★★ | §8.17 |
| C43 | `reference/02-composants/C43-logo-navbar.png` | ★★ | §2.1 |
| C44 | `reference/02-composants/C44-ligne-total.png` | ★ | §8.6 |
| S01 | `reference/03-etats/S01-survol-ligne.png` | ★★★ | §9.1 |
| S02 | `reference/03-etats/S02-survol-bouton-new.png` | ★★ | §9.1 |
| S03 | `reference/03-etats/S03-survol-bouton-principal.png` | ★★ | §9.1 |
| S04 | `reference/03-etats/S04-focus-champ.png` | ★★★ | §9.2, §17 (D3) |
| S05 | `reference/03-etats/S05-focus-clavier.png` | ★★★ | §9.2, §13 |
| S06 | `reference/03-etats/S06-bouton-desactive.png` | ★★ | §9.1 |
| S07 | `reference/03-etats/S07-description-tronquee.png` | ★★ | §10.4 |
| S08 | `reference/03-etats/S08-selection-multiple-active.png` | ★★ | §17 (D8) |
| S09 | `reference/03-etats/S09-graphique-infobulle.png` | ★★ | §11.5 |
| S10 | `reference/03-etats/S10-recherche-gp-fleches.png` | ★★ | §8.15 |
| S11 | `reference/03-etats/S11-import-bouton-inactif.png` | ★★ | §8.16 |
| S12 | `reference/03-etats/S12-lien-open-survol.png` | ★ | §9.1 |
| S13 | `reference/03-etats/S13-champ-invalide-navigateur.png` | ★ | §13 |
| S14 | `reference/03-etats/S14-mode-liaison-bouton.png` | ★ | §9.1 |
| R01 | `reference/04-responsive/R01-dashboard-768.png` | ★★ | §14 |
| R02 | `reference/04-responsive/R02-dashboard-390.png` | ★★★ | §14 |
| R03 | `reference/04-responsive/R03-liste-paiements-768.png` | ★★ | §14 |
| R04 | `reference/04-responsive/R04-liste-paiements-390.png` | ★★★ | §14 |
| R05 | `reference/04-responsive/R05-vue-paiement-390.png` | ★★ | §14 |
| R06 | `reference/04-responsive/R06-formulaire-paiement-390.png` | ★★ | §14 |
| R07 | `reference/04-responsive/R07-login-390.png` | ★ | §14 |
| R08 | `reference/04-responsive/R08-navbar-390.png` | ★★ | §14 |
| R09 | `reference/04-responsive/R09-popup-confirmation-390.png` | ★ | §14 |
| R10 | `reference/04-responsive/R10-filtres-390.png` | ★★ | §14 |

### 19.4 Licences
Bootstrap 5.3.3 (MIT) · Bootstrap Icons 1.11.3 (MIT) · Chart.js 4.4.7 (MIT) · Inter (SIL Open Font License 1.1). Le **logo est la propriété de son titulaire** et n'est pas sous licence ouverte.

### 19.5 Historique
| Version | Date | Changement |
|---|---|---|
| 1.0 | 12/11/2026 | Première version : audit du design réel, tokens, composants, accessibilité, revue D1 – D19 |
