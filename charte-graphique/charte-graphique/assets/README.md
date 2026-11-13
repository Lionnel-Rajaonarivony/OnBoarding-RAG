# Assets graphiques

Tout ce que l'application utilise comme image, icône ou planche de référence. **La source de vérité reste
`app.css` (`:root`)** : ces fichiers servent à **voir** le design system, à le présenter et à préparer des maquettes.

## Contenu

| Fichier / dossier | Quoi | Utilisation |
|---|---|---|
| `images/datamine-logo.png` | Logo (1352 x 197 px, fond transparent) : marque hexagonale en deux bleus (`#6088A4`, `#84C0D8`) + mot-symbole **blanc** | Barre de navigation (largeur 168 px, 148 px sous 768 px). **Fond sombre uniquement** (`#313030`) |
| `palette.svg` | Planche de la palette : couleurs de base, dérivés, échelle de statut, puces GP, contrastes | Présentation, maquettes |
| `statuts-et-messages.svg` | Planche des composants de statut : badges de statut, compteurs, pastilles à bascule, messages, boutons | Présentation, maquettes |
| `icons/` | **67 icônes Bootstrap Icons 1.11.3 en SVG** (viewBox 16 x 16, `fill="currentColor"` : elles prennent la couleur du texte) | Maquettes, documents. Dans l'application elles viennent de la **police** `bootstrap-icons` (CDN) |

## Polices et bibliothèques externes (chargées par CDN, non copiées ici)

| Ressource | Version | Licence | Usage |
|---|---|---|---|
| Inter (Google Fonts) | graisses 400 et 600 | SIL Open Font License | Toute la typographie |
| Bootstrap | 5.3.3 (CSS seulement, son JS n'est pas chargé) | MIT | Grille, reboot, tableaux, formulaires (surchargés par `app.css`) |
| Bootstrap Icons | 1.11.3 | MIT | Toutes les icônes |
| Chart.js | 4.4.7 | MIT | Graphiques du dashboard |

## Règles d'usage des assets

- **Logo** : uniquement sur fond sombre ; jamais déformé, recoloré, ombré ou placé sur une photo ; zone de protection
  = la moitié de la hauteur du logo ; largeur minimale 120 px. Voir la charte, chapitre 2.
- **Icônes** : toujours **accompagnées d'un libellé** (sauf les icônes de tri et de dépliage) ; couleur = celle du texte
  (`currentColor`), `#608BA6` pour les icônes d'accent ; tailles du chapitre 7 de la charte.
- Ne **pas** ajouter d'icône sans l'inscrire dans le dictionnaire de la charte (chapitre 7) et dans le tableau ci-dessous.
- Ajouter un asset = le copier ici **et** le décrire dans ce fichier.

## Inventaire des icônes (67)

Le code point (`U+F...`) est celui de la police ; « CSS (code point) » = icône écrite dans `app.css` par son code
(badges de statut, messages, flèches de tri, chevron de panneau).

| Aperçu | Nom | Code point | Rôle dans l'application | Utilisé dans |
|---|---|---|---|---|
| ![arrow-down-up](icons/arrow-down-up.svg) | `arrow-down-up` | `U+F127` | Sortable column (CSS) | CSS (code point) |
| ![arrow-left](icons/arrow-left.svg) | `arrow-left` | `U+F12F` | Back | payment/import.html, payment/view.html |
| ![arrow-right](icons/arrow-right.svg) | `arrow-right` | `U+F138` | "Open ..." links (after the label) | dashboard/dashboard.html |
| ![bar-chart-line](icons/bar-chart-line.svg) | `bar-chart-line` | `U+F17C` | Open the Power BI report | dashboard/dashboard.html |
| ![bar-chart](icons/bar-chart.svg) | `bar-chart` | `U+F17E` | View chart (toggle) | static/js/app.js |
| ![box-arrow-in-right](icons/box-arrow-in-right.svg) | `box-arrow-in-right` | `U+F1BE` | Log in | auth/login.html |
| ![briefcase](icons/briefcase.svg) | `briefcase` | `U+F1CC` | Job position (New job position button and dialog) | user/users.html, user/_new_job_position_dialog.html |
| ![calendar3](icons/calendar3.svg) | `calendar3` | `U+F214` | Payments per day / week / month card | dashboard/dashboard.html |
| ![caret-down-fill](icons/caret-down-fill.svg) | `caret-down-fill` | `U+F229` | Column sorted descending (CSS) | CSS (code point) |
| ![caret-up-fill](icons/caret-up-fill.svg) | `caret-up-fill` | `U+F235` | Column sorted ascending (CSS) | CSS (code point) |
| ![cash-stack](icons/cash-stack.svg) | `cash-stack` | `U+F246` | KPI Received in USD / ZAR | dashboard/dashboard.html |
| ![check-circle-fill](icons/check-circle-fill.svg) | `check-circle-fill` | `U+F26A` | Success message, COMPLETED, VALIDATED, ACTIVE, SUCCESS, toggle on (CSS) | CSS (code point) |
| ![check-circle](icons/check-circle.svg) | `check-circle` | `U+F26B` | Save, Confirm | auth/password.html, client/form.html, currency/form.html (+5) |
| ![check-lg](icons/check-lg.svg) | `check-lg` | `U+F633` | Confirmation | payment/import.html |
| ![check2-circle](icons/check2-circle.svg) | `check2-circle` | `U+F270` | Validate | dashboard/dashboard.html, gp-invoice/form.html, gp-invoice/list.html (+1) |
| ![check2-square](icons/check2-square.svg) | `check2-square` | `U+F271` | Matching status card | dashboard/dashboard.html |
| ![check2](icons/check2.svg) | `check2` | `U+F272` | Default icon of the confirmation dialog | static/js/app.js |
| ![chevron-down](icons/chevron-down.svg) | `chevron-down` | `U+F282` | Open / close arrow of a panel (CSS) | CSS (code point) |
| ![chevron-left](icons/chevron-left.svg) | `chevron-left` | `U+F284` | Pager: previous page | audit/list.html, fragments/pagination.html |
| ![chevron-right](icons/chevron-right.svg) | `chevron-right` | `U+F285` | Breadcrumb separator, unfold arrow of a group, "go" hint | audit/list.html, auth/password.html, client/form.html (+13) |
| ![circle-half](icons/circle-half.svg) | `circle-half` | `U+F288` | PARTIAL (CSS) | CSS (code point) |
| ![circle](icons/circle.svg) | `circle` | `U+F28A` | Default status icon: NOT MATCHED (CSS) | CSS (code point) |
| ![compass](icons/compass.svg) | `compass` | `U+F2D1` | 404 Page not found | error/404.html |
| ![currency-dollar](icons/currency-dollar.svg) | `currency-dollar` | `U+F636` | Currencies (title, empty state) | currency/list.html |
| ![currency-exchange](icons/currency-exchange.svg) | `currency-exchange` | `U+F638` | Currency form header | currency/form.html |
| ![dash-circle](icons/dash-circle.svg) | `dash-circle` | `U+F2E6` | INACTIVE (CSS) | CSS (code point) |
| ![dash-lg](icons/dash-lg.svg) | `dash-lg` | `U+F63B` | Close the details of an audit row | audit/list.html |
| ![diagram-2](icons/diagram-2.svg) | `diagram-2` | `U+F2EC` | Matching (payment view) | payment/view.html |
| ![exclamation-circle](icons/exclamation-circle.svg) | `exclamation-circle` | `U+F333` | Request error page | error/400.html, error/4xx.html |
| ![exclamation-octagon](icons/exclamation-octagon.svg) | `exclamation-octagon` | `U+F337` | Server error page | error/500.html, error/5xx.html |
| ![exclamation-triangle-fill](icons/exclamation-triangle-fill.svg) | `exclamation-triangle-fill` | `U+F33A` | Warning message (CSS) | CSS (code point) |
| ![eye](icons/eye.svg) | `eye` | `U+F341` | View, Preview | payment/import.html, payment/list.html, payment/view.html |
| ![file-earmark-arrow-up](icons/file-earmark-arrow-up.svg) | `file-earmark-arrow-up` | `U+F358` | Import: choose the file | payment/import.html |
| ![file-earmark-spreadsheet](icons/file-earmark-spreadsheet.svg) | `file-earmark-spreadsheet` | `U+F389` | Attachment / spreadsheet file | payment/form.html |
| ![file-earmark-x](icons/file-earmark-x.svg) | `file-earmark-x` | `U+F38F` | 413 File too large | error/413.html |
| ![funnel](icons/funnel.svg) | `funnel` | `U+F3E1` | Filter | audit/list.html, client/list.html, dashboard/dashboard.html (+3) |
| ![hourglass-split](icons/hourglass-split.svg) | `hourglass-split` | `U+F41F` | PENDING ... , KPI Unallocated (CSS) | dashboard/dashboard.html |
| ![house-door](icons/house-door.svg) | `house-door` | `U+F423` | Breadcrumb: Home | audit/list.html, auth/password.html, client/form.html (+12) |
| ![info-circle-fill](icons/info-circle-fill.svg) | `info-circle-fill` | `U+F430` | Info message (CSS) | CSS (code point) |
| ![info-circle](icons/info-circle.svg) | `info-circle` | `U+F431` | Hint under a row of fields, KPI help | dashboard/dashboard.html, payment/form.html |
| ![journal-plus](icons/journal-plus.svg) | `journal-plus` | `U+F442` | New note | payment/view.html |
| ![key](icons/key.svg) | `key` | `U+F44F` | Change my password | auth/password.html |
| ![link-45deg](icons/link-45deg.svg) | `link-45deg` | `U+F470` | Link payments, GP invoice link | dashboard/dashboard.html, payment/gp-form.html, payment/list.html (+1) |
| ![paperclip](icons/paperclip.svg) | `paperclip` | `U+F4B3` | Attachment | payment/import.html, payment/list.html, payment/view.html |
| ![pencil-square](icons/pencil-square.svg) | `pencil-square` | `U+F4CA` | Edit | client/list.html, currency/list.html, gp-invoice/list.html (+3) |
| ![people](icons/people.svg) | `people` | `U+F4D0` | Clients (title, Top clients card) | client/list.html, dashboard/dashboard.html, user/list.html |
| ![person-badge](icons/person-badge.svg) | `person-badge` | `U+F4D3` | User form header | user/form.html |
| ![person-circle](icons/person-circle.svg) | `person-circle` | `U+F4D7` | Signed-in user (navigation bar) | fragments/navbar.html |
| ![person-gear](icons/person-gear.svg) | `person-gear` | `U+F8A7` | Users (title) | user/list.html |
| ![person-plus](icons/person-plus.svg) | `person-plus` | `U+F4DD` | New user | user/list.html |
| ![person-vcard](icons/person-vcard.svg) | `person-vcard` | `U+F8C9` | Client form header | client/form.html |
| ![person-x](icons/person-x.svg) | `person-x` | `U+F4E0` | "Without client" toggle and KPI | dashboard/dashboard.html, payment/list.html |
| ![plus-lg](icons/plus-lg.svg) | `plus-lg` | `U+F64D` | New ... buttons; open the details of an audit row | audit/list.html, client/list.html, currency/list.html (+3) |
| ![receipt-cutoff](icons/receipt-cutoff.svg) | `receipt-cutoff` | `U+F50E` | Payments (title, KPI, card) | dashboard/dashboard.html, payment/list.html, payment/view.html |
| ![receipt](icons/receipt.svg) | `receipt` | `U+F50F` | GP invoice, "Without invoice amount" toggle | gp-invoice/form.html, gp-invoice/list.html, payment/list.html (+1) |
| ![search](icons/search.svg) | `search` | `U+F52A` | Empty state: no result | client/list.html, gp-invoice/list.html, user/list.html |
| ![shield-check](icons/shield-check.svg) | `shield-check` | `U+F52F` | Audit logs (title) | audit/list.html |
| ![shield-lock](icons/shield-lock.svg) | `shield-lock` | `U+F538` | 403 Access denied | error/403.html |
| ![slash-circle](icons/slash-circle.svg) | `slash-circle` | `U+F567` | IGNORED, KPI Without invoice amount (CSS) | dashboard/dashboard.html, error/405.html |
| ![speedometer2](icons/speedometer2.svg) | `speedometer2` | `U+F580` | Dashboard (title) | dashboard/dashboard.html |
| ![table](icons/table.svg) | `table` | `U+F5AA` | View table (toggle) | dashboard/dashboard.html, payment/import.html, static/js/app.js |
| ![toggle-off](icons/toggle-off.svg) | `toggle-off` | `U+F5D5` | Deactivate a user | user/list.html |
| ![toggle-on](icons/toggle-on.svg) | `toggle-on` | `U+F5D6` | Activate a user | user/list.html |
| ![trash3](icons/trash3.svg) | `trash3` | `U+F78B` | Delete | client/list.html, currency/list.html, gp-invoice/list.html (+2) |
| ![upload](icons/upload.svg) | `upload` | `U+F603` | Import | payment/import.html, payment/list.html |
| ![x-circle-fill](icons/x-circle-fill.svg) | `x-circle-fill` | `U+F622` | Error message, NOT RESOLVED, FAILURE (CSS) | CSS (code point) |
| ![x-circle](icons/x-circle.svg) | `x-circle` | `U+F623` | Cancel, Unlink, Clear | auth/password.html, client/form.html, currency/form.html (+7) |
| ![x-lg](icons/x-lg.svg) | `x-lg` | `U+F659` | Remove a filter chip | fragments/filter.html |
