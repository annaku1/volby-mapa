# Kdo vyhrál ve vaší obci

### 👉 [Otevřít mapu: annaku1.github.io/volby-mapa](https://annaku1.github.io/volby-mapa/)

Interaktivní mapa vítězů voleb do Poslanecké sněmovny Parlamentu ČR (3.–4. října 2025) ve všech 6 254 obcích České republiky.

- Barva obce = strana, která v obci získala nejvíce platných hlasů.
- Sytost barvy = podíl hlasů vítěze (méně než 30 %, 30–40 %, 40–50 %, více než 50 %).
- Po najetí myší (nebo klepnutí) se v panelu zobrazí výsledky obce: počet voličů, účast a sedm nejsilnějších stran.

Mapa funguje na počítači i na mobilu. Lokálně ji otevřete souborem `index.html` (potřebuje připojení k internetu kvůli knihovně Leaflet a mapovému podkladu).

## Data

| Zdroj | Co z něj je |
|---|---|
| [ČSÚ, volby.cz – otevřená data PS 2025](https://www.volby.cz/opendata/ps2025/ps2025_opendata.htm) | Výsledky po volebních okrscích (`pst4.csv`, `pst4p.csv`), číselník obcí (`pscoco.csv`), seznam stran (`psrkl.csv`) |
| [ČÚZK, RÚIAN – výměnný formát](https://vdp.cuzk.gov.cz/) | Generalizované hranice obcí (soubor `ST_UKSG`, stav k 31. 10. 2026) |
| [Esri World Gray Canvas](https://www.arcgis.com/) | Šedý mapový podklad |

## Postup zpracování

1. Výsledky z 14 819 okrsků jsou sečteny za obce. Městské části a obvody statutárních měst (Praha, Brno, Ostrava, Plzeň aj.) jsou sečteny za celé město podle sloupce `OBEC_PREZ` v číselníku obcí.
2. Kontrola: součet za ČR dává účast 68,95 % a ANO 34,5 %, SPOLU 23,4 %, STAN 11,2 %, což odpovídá oficiálním výsledkům ČSÚ.
3. Hranice obcí jsou převedeny z S-JTSK (EPSG:5514) do WGS84, zjednodušeny s tolerancí 25 m a zakódovány do kompaktního formátu v `data.js`. Hranice krajů vznikly sloučením obcí.
4. Spárování: všechny obce s výsledky mají hranici. Čtyři vojenské újezdy (Boletice, Březina, Hradiště, Libavá) volební okrsek nemají a v mapě jsou šedé. Hlasy ze zahraničí (37 654 voličů v seznamu) nejsou v mapě, ale jsou v celostátních číslech v panelu.
5. Ve 48 malých obcích skončily první dvě strany se stejným počtem hlasů; v mapě jsou označeny jako remíza.

Skripty jsou ve složce `scripts/` (Python 3, knihovny `shapely` a `pyproj`):

```
python scripts/parse_ruian.py ruian/20261031_ST_UKSG.xml work/obce_raw.json
python scripts/aggregate.py
python scripts/build_data.py
```

Skripty čekají stažená data ve složkách `dl/` (rozbalené ZIPy z volby.cz) a `ruian/` (rozbalený XML z ČÚZK).

## Technologie

[Leaflet 1.9.4](https://leafletjs.com) s vykreslováním do canvasu, bez dalších knihoven.
