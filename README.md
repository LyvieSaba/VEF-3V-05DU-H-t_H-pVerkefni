# VEF-3V-05DU-H-t_HopVerkefni

**Authors:**  John og Sigurbjörn
**Course:** VEF-3V-05DU, Tölvubraut, Tækniskólinn
**2026**

## Frame Work
flask + python

### About
Our web app lets people search for and learn many different card games. You can filter or search for exactly what you want. For example, if there are four of you, filter for 4 players; if you want to play for 30 minutes, filter for 30 minutes. You can also choose how many games the site shows you. When you press Search, you get a list of games that suit your group. Pick the game you want to play, and the app shows you how to play it, with all the rules and examples.

The problem we want to solve is that most people only know a few games and end up playing the same games over and over again, people also often disagree about the rules in the middle of a game. Our app puts everything in one place. You can search and filter games and find hundreds of games suitable for your group, with clear step by step examples and rules


### user stories:

**Beginner**
1. As a beginner, I want to read step-by-step rules with examples so that I can learn a new game like Go Fish or Solitaire without anyone teaching me.

**Parent / family**

2. As a parent, I want to filter games by age and number of players so that I can find a game the whole family can play together.

**Friend group**

3. As someone hanging out with friends, I want to filter by number of players and play time so that we can quickly find a game that fits our group and the time we have.

**Experienced player**

4. As an experienced player, I want to see games similar to the ones I already like so that I can find new games I'll enjoy.
5. As an experienced player, I want to browse games by category so that I can find the type of game I'm in the mood for.

**Rule checker**

6. As a player in the middle of a game, I want to quickly look up a specific rule so that we can settle arguments, like whether my sister cheated in Ólsen ólsen.

### Wireframe
![Local Image](documentation/Wireflow.png "Local Image Title")
![Local Image](documentation/WireframeMynd.jpg "Local Image Title")

### Mockup
#### Heima Síða
https://www.figma.com/make/DA2NwnzaA0WOoVwDhvay0K/Card-Game-Finder-Homepage?t=sB5StYNy4v2nHYLh-1
![Local Image](documentation/Frumgerd.png "Local Image Title")

---

## How to run

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in Chrome or Edge. The database (`instance/cardgames.db`) is created and filled with sample games the first time the app starts.

## Folder structure

```
app.py            Routes (pages + API). No game logic here.
games.py          Game and GameLibrary classes: search, filters, sorting, random game
models.py         Database tables (Flask-SQLAlchemy)
templates/        Jinja templates. layout.html has the shared frame, the other pages extend it
static/css/       Materialize + our own style.css
documentation/    Wireframes, mockup and screenshots
```

## Special features (sérvirkni)

- **Search with many filters at once:** name, number of players, youngest age, play time (from/to), category and difficulty. A game only shows up if it passes every filter (`Game.matches()` in games.py).
- **Player count check:** a game fits if your group size is between its min and max players (`Game.fits_players()`).
- **Sorting:** by name, shortest, longest or easiest first (`GameLibrary.sort()`).
- **Shuffle:** mixes the result list in a random order.
- **Random game:** picks a random game, and never the same one twice in a row. The last 20 rolls are saved in the session, so you can go back and forward between them with Previous/Next.
- **Browse by category:** the category cards on the home page.
- **Step-by-step rules:** each game has its rules saved as numbered steps in the database.
- **Bad input is handled:** wrong values in the URL (like `?players=abc`) are ignored instead of crashing, and a game that doesn't exist shows our own 404 page.
- **English / Icelandic:** one button switches the whole site between languages.

## Database and data model

SQLite with Flask-SQLAlchemy. The data is saved in a file, so it stays between visits and restarts.
More details (in Icelandic) are in [DATABASE.md](DATABASE.md).

**Game**

| Column | Type | Meaning |
|---|---|---|
| id | Integer, primary key | |
| name | String | Name of the game |
| game_type, status | String | From the first version of the database |
| min_players, max_players | Integer | How many can play |
| minutes | Integer | About how long one game takes |
| category | String | e.g. Fjölskylduspil, Herkænskuspil, Einspil |
| difficulty | Integer | 1 = easy, 2 = medium, 3 = hard |
| min_age | Integer | Youngest age that can play |

**Rule**

| Column | Type | Meaning |
|---|---|---|
| id | Integer, primary key | |
| game_id | Integer, foreign key → Game.id | Which game the rule belongs to |
| step_number | Integer | Order of the steps |
| text | Text | The rule itself |

**Player** (id, username, email) and **Move** (id, game_id → Game, player_id → Player, card, action, timestamp) are for playing games later.

**Relationships:** one Game has many Rules (one-to-many). A Move belongs to one Game and one Player.

## API

All API endpoints return JSON.

### `GET /api/leit`
Search for games. Takes the same filters as the website: `q`, `players`, `min_time`, `time`, `flokkur`, `erfidleiki`, `aldur`, `rada`.

Request:
```
GET /api/leit?players=2&time=10
```
Response `200 OK`:
```json
[
  {
    "id": 2,
    "name": "Kani",
    "category": "Fjölskylduspil",
    "difficulty": 2,
    "min_players": 2,
    "max_players": 4,
    "min_age": 10,
    "minutes": 10,
    "rules": ["..."]
  }
]
```
If nothing matches, the answer is an empty list `[]`.

### `GET /api/flokkar`
All categories.

Response `200 OK`:
```json
["Einspil", "Fjölskylduspil", "Herkænskuspil"]
```

## Pages

| Address | Page |
|---|---|
| `/` | Home: categories, random button and filters |
| `/leit` | Search results |
| `/spil/<id>` | One game with its rules (404 if it doesn't exist) |
| `/handahof` | Random game |
| `/tungumal` | Switch English / Icelandic |


## Summary 

We made a Flask app where you can search for card games with many filters, sort and shuffle the results, get a random game and read the rules step by step, in English or Icelandic. The games and rules are stored in an SQLite database.

