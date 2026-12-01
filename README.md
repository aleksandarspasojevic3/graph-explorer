# Graph Explorer

SOK projekat: platforma za vizualizaciju grafova sa plugin-ovima za ucitavanje i prikaz podataka.

## Tim

- Ilija Todorovic SV31/2024
- Aleksandar Spasojevic SV68/2024
- Stefan Dragovic SV35/2024

## Struktura projekta

| Folder | Komponenta | Opis                                                        |
|---|---|-------------------------------------------------------------|
| `api` | `sok-api` | Model grafa i apstrakcije plugin-ova                        |
| `platform` | `sok-core` | Platforma: prepoznavanje plugin-ova, pretraga i filtriranje |
| `json_datasource` | `sok-json-datasource` | Data source plugin za JSON                                  |
| `xml_datasource` | `sok-xml-datasource` | Data source plugin za XML                                   |
| `simple_visualizer` | `sok-simple-visualizer` | Visualizer plugin za jednostavan prikaz                     |
| `block_visualizer` | `sok-block-visualizer` | Visualizer plugin za prikaz cvorova kao blokova             |
| `graph_explorer` | — | Django web aplikacija                                       |

## Kontrolna tacka 1

- Model podrzava usmerene i neusmerene grafove, tipizirane atribute, proveru povezanosti i ciklusa i izdvajanje podgrafa.
- Pretraga i filtriranje vracaju podgraf. Filter poredi vrednosti prema tipu atributa, a pretraga i filter mogu da se primene uzastopno.
- Platforma pronalazi izvore i vizuelizatore preko entry point grupa `sok.datasource` i `sok.visualizer`. Komunikacija od ucitavanja grafa do HTML prikaza proverena je testovima sa stub plugin-ovima.

Posle instalacije komponenti, iz korena repozitorijuma i sa aktiviranim virtuelnim okruzenjem, pokrenuti sve testove:

```shell
pytest
```

## Instalacija

Potreban je Python 3.11 ili noviji.

1. Napraviti i aktivirati virtuelno okruzenje:

   ```shell
   python -m venv venv
   ```

   Windows:
   ```shell
   venv\Scripts\activate
   ```

   Linux / macOS:
   ```shell
   source venv/bin/activate
   ```

2. Instalirati neophodne pakete:

   ```shell
   pip install -r requirements.txt
   ```

3. Instalirati komponente i plugin-ove:

   ```shell
   pip install -e ./api -e ./platform -e ./json_datasource -e ./xml_datasource -e ./simple_visualizer -e ./block_visualizer
   ```

## Pokretanje

| | Windows | Linux / macOS |
|---|---|---|
| Pravljenje virtuelnog okruzenja | `python -m venv venv` | `python3 -m venv venv` |
| Aktivacija virtuelnog okruzenja | `venv\Scripts\activate` | `source venv/bin/activate` |
| Instalacija paketa | `pip install -r requirements.txt` | `pip install -r requirements.txt` |
| Testovi (iz korena projekta) | `pytest` | `pytest` |
| Server | `cd graph_explorer` pa `python manage.py runserver` | `cd graph_explorer` pa `python3 manage.py runserver` |
| Reinstalacija i pokretanje | `python reinstall.py` | `python3 reinstall.py` |

Aplikacija je dostupna na http://127.0.0.1:8000.

## Reinstalacija komponenti

Skripta `reinstall.py` pravi virtuelno okruženje ako ne postoji, ponovo instalira sve komponente i pokreće server. Virtuelno okruženje ne mora biti aktivirano.

```shell
python reinstall.py
```

Samo reinstalacija, bez pokretanja servera:

```shell
python reinstall.py --no-server
```