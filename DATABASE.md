# Gagnagrunnur – SQLite + Flask-SQLAlchemy

## Af hverju SQLite?
SQLite er mælt með í námskeiðinu fyrir einfaldar gagnagrunnstengdar veflausnir.
- Enginn aukahugbúnaður þarf að setja upp
- Gagnagrunnurinn er ein skrá (`instance/cardgames.db`)
- Fullkomlega samhæft við Flask og OOP (klasarnir eru módel)

## Módel (models.py)
- **Game** – leikir: nafn, fjöldi leikmanna (min/max), tími í mínútum, flokkur, erfiðleiki (1–3) og lágmarksaldur
- **Rule** – eitt skref í reglum leiks (game_id, step_number, text)
- **Player** – leikmenn (username, email)
- **Move** – skrá yfir hreyfingar í leik (game_id, player_id, card, action, timestamp)

## Tengsl
- Einn **Game** á margar **Rule** (one-to-many). `Rule.game_id` er foreign key á `Game.id`.
- **Move** tengist einum **Game** og einum **Player** með foreign keys.

## Hvernig á að keyra
```
pip install -r requirements.txt
python app.py
```
Gagnagrunnurinn er búinn til og fylltur með sýnileikjum þegar appið keyrir í fyrsta skipti.

Ef módelinu er breytt (nýr dálkur) þarf að eyða `instance/cardgames.db` og keyra appið aftur, því `db.create_all()` bætir ekki nýjum dálkum við töflur sem eru til.

## API leiðir
- `/api/leit` — leitar í leikjum og skilar JSON (sömu síur og á vefnum)
- `/api/flokkar` — skilar öllum flokkum sem JSON

Nánari lýsing með dæmum er í [README.md](README.md).
