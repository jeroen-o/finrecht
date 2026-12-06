# FINrecht.nl

Wetten voor de financiële dienstverlening – een initiatief van de NVHP.
Live: https://finrecht.nl (GitHub Pages, custom domain via `CNAME`).

## Pagina's
- `index.html` – wettenoverzicht per rubriek
- `alfabet.html`, `afkortingen.html`
- `zoeken-in-alle-wetten.html` – doorverwijzing (zoeken zit nu in de zoekbalk bovenaan elke pagina)
- `belastingplan-2027.html` – wijzigingen Belastingplan 2027 met status per maatregel
- `disclaimer.html`

## Techniek
- Geen build-stap; statische HTML.
- `assets/style.css` – NVHP-huisstijl (League Spartan/Ruda, navy #234765, mint #80c7a4).
- `assets/zoeker.js` + `assets/zoekindex.js` – directe zoeker bovenaan (sticky header) over alle wetten en URL's; geen externe diensten, geen opslag.
- Google Programmable Search (cx `37e8c3c082d4b4d08`) voor zoeken in de volledige wetteksten.
- Na het wijzigen van de CSS/JS het versienummer (`?v=`) in de HTML ophogen i.v.m. caching.
