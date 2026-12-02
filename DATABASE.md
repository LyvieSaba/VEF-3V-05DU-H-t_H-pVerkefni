# Gagnagrunnur – SQLite + Flask-SQLAlchemy

## Af hverju SQLite?
SQLite er mælt með í námskeiðinu fyrir einfaldar gagnagrunnstengdar veflausnir.
- Enginn aukahugbúnaður þarf að setja upp
- Gagnagrunnurinn er ein skrá (`cardgames.db`)
- Fullkomlega samhæft við Flask og OOP (klasarnir eru módel)

## Módel
- **Player** – leikmenn
- **Game** – leikir
- **GamePlayer** – tenging milli leikmanns og leiks
- **Move** – skrá yfir hreyfingar í leik

## Hvernig á að keyra
bash
## Núverandi módel
- **Game**: Geymir upplýsingar um leiki (nafn, fjölda leikmanna, tíma, reglur, flokk).
- Reglurnar eru geymdar sem listi af skrefum.

## API leiðir
- `/api/games` — skilar öllum leikjum
- `/api/games/<id>` — skilar einum leik með reglum
- `/leit` — leitar í leikjum
- `/flokkar` — skilar öllum flokkum
```
pip install -r requirements.txt
python app.py
