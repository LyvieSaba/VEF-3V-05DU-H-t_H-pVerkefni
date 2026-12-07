import random

# Names for the difficulty numbers, used on the web pages
DIFFICULTY_NAMES = {1: "Easy", 2: "Medium", 3: "Hard"}

class Game:

    def __init__(self, id, name, min_players, max_players, minutes, rules, category="Annað", difficulty=1, min_age=6):
        self.id = id
        self.name = name
        self.min_players = min_players
        self.max_players = max_players
        self.minutes = minutes
        self.rules = rules  # a list of steps, one string per step
        self.category = category  # e.g. "Fjölskylduspil"
        self.difficulty = difficulty  # 1 = easy, 2 = medium, 3 = hard
        self.min_age = min_age  # youngest age that can play

    def to_dict(self):
        """The game as a dictionary, so Flask can send it as JSON."""
        return {
            "id": self.id,
            "name": self.name,
            "min_players": self.min_players,
            "max_players": self.max_players,
            "minutes": self.minutes,
            "rules": self.rules,
            "category": self.category,
            "difficulty": self.difficulty,
            "min_age": self.min_age,
        }

    def difficulty_name(self):
        """The difficulty as a word, for the web pages."""
        return DIFFICULTY_NAMES.get(self.difficulty, "?")

    def fits_players(self, players):
        """True if this many people can play the game."""
        return self.min_players <= players <= self.max_players

    def matches(self, text="", players=None, max_minutes=None, category=None, min_minutes=None, difficulty=None, age=None):
        """True if the game matches the search text and filters.
        Every filter is optional: None (or "") means "don't filter on this"."""
        if text and text.lower() not in self.name.lower():
            return False
        if players is not None and not self.fits_players(players):
            return False
        if max_minutes is not None and self.minutes > max_minutes:
            return False
        if category and category.lower() != self.category.lower():
            return False
        if min_minutes is not None and self.minutes < min_minutes:
            return False
        if difficulty is not None and self.difficulty != difficulty:
            return False
        if age is not None and self.min_age > age:
            return False  # too hard for someone that young
        return True


class GameLibrary:
    """All the games with ways to search and look them up"""

    def __init__(self, games):
        self.games = games

    @classmethod
    def from_database(cls):
        """Load all games from the database and turn each row into a Game."""
        # The database class is also called Game, so we call it GameRow here
        from models import Game as GameRow

        games = []
        for row in GameRow.query.order_by(GameRow.id).all():
            rules = [rule.text for rule in row.rules]
            games.append(Game(row.id, row.name, row.min_players, row.max_players, row.minutes, rules, row.category, row.difficulty, row.min_age))
        return cls(games)
    
    def search(self, text="", players=None, max_minutes=None, category=None,
               min_minutes=None, difficulty=None, age=None, sort_by=None):
        """Return a list of the games that match, sorted if sort_by is given."""
        found = [game for game in self.games
                 if game.matches(text, players, max_minutes, category, min_minutes, difficulty, age)]
        return self.sort(found, sort_by)

    @staticmethod
    def sort(games, sort_by):
        """Sort games by "nafn" (A-Z), "stutt" (shortest first), "langt" (longest first)
        or "audvelt" (easiest first). Anything else keeps the order."""
        if sort_by == "nafn":
            return sorted(games, key=lambda game: game.name.lower())
        if sort_by == "stutt":
            return sorted(games, key=lambda game: game.minutes)
        if sort_by == "langt":
            return sorted(games, key=lambda game: game.minutes, reverse=True)
        if sort_by == "audvelt":
            return sorted(games, key=lambda game: game.difficulty)
        return games
    
    def categories(self):
        """Return every category name once, sorted A-Z."""
        return sorted({game.category for game in self.games})

    def get(self, game_id):
        """Return the game with this id or None if it doesnt exist"""
        for game in self.games:
            if game.id == game_id:
                return game
        return None

    def random_game(self, not_id=None):
        """Return one random game. not_id: a game we just showed, so we don't get it twice in a row"""
        choices = [game for game in self.games if game.id != not_id]
        return random.choice(choices or self.games)

# The starting games. They are copied into the database the first time the app runs.
SAMPLE_GAMES = [
    Game(1, "Ólsen ólsen", 2, 6, 15, [
        "Hver leikmaður fær 7 spil (5 ef þið eruð fleiri en 4).",
        "Eitt spil fer upp í loft, restin er bunki.",
        "Settu út spil í sömu sort eða sama gildi og efsta spilið.",
        "Áttan má fara á allt og þá velur þú nýja sort.",
        "Segðu „Ólsen“ þegar þú átt eitt spil eftir og „Ólsen ólsen“ þegar þú klárar.",
    ], "Fjölskylduspil"),
    Game(2, "Kani", 2, 4, 15, [
        "Leikmenn sitja ská við hvorn annan. Ekki stokka of mikið.",
        "Ás er hæsta spilið, svo kóngur, drottning, gosi o.s.frv.",
        "Áður en spilað er segja leikmenn hversu margar umferðir þeir ætla að vinna. 13 kallast Kani.",
        "Solo Kani þýðir að þú spilar einn og tap kostar -100 stig.",
        "Ef einhver leggur út sort sem þú átt verður þú að spila hana.",
        "Ef einhver leggur út tromp verður þú að leggja út tromp ef þú átt.",
        "Að tapa venjulegum Kana gefur -50 stig. Sigurvegarar fá stig jafnt fjölda umferða sem þeir unnu.",
    ], "Fjölskylduspil"),
    Game(3, "Rommí", 2, 6, 45, [
        "Hver leikmaður fær 7 spil (10 ef þið eruð bara 2).",
        "Eitt spil fer upp í loft í kastbunka, restin er dráttarbunki.",
        "Í hverri umferð dregur þú eitt spil, annaðhvort úr bunkanum eða kastbunkanum.",
        "Leggðu niður sett: þrjú eða fjögur spil með sama gildi, eða röð í sömu sort (t.d. 5-6-7 í hjarta).",
        "Þú mátt líka bæta spilum við sett sem eru þegar á borðinu.",
        "Endaðu umferðina á því að kasta einu spili í kastbunkann.",
        "Sá sem losnar fyrst við öll spilin sín vinnur.",
    ], "Herkænskuspil"),
    Game(4, "Kapall", 1, 1, 10, [
        "Leggðu 7 bunka á borðið: 1 spil í þann fyrsta, 2 í næsta og svo framvegis upp í 7. Efsta spilið í hverjum bunka snýr upp.",
        "Restin af spilunum er dráttarbunki.",
        "Markmiðið er að raða öllum spilunum í 4 bunka, einn fyrir hverja sort, frá ás upp í kóng.",
        "Á borðinu má setja spil á spil sem er einu hærra og í öðrum lit (t.d. rauða 6 á svarta 7).",
        "Aðeins kóngur má fara á autt pláss.",
        "Þegar þú kemst ekki lengra, dragðu spil úr bunkanum.",
    ], "Einspil"),
    Game(5, "Svarti Pétur", 2, 6, 15, [
        "Svartipétur er svarti jokerinn.",
        "Leikmenn fá jafn mörg spil. Leggið niður öll pör sem þið eigið.",
        "Til skiptis dregur leikmaður eitt spil frá næsta leikmanni.",
        "Ef þú færð par leggur þú það niður.",
        "Sá sem situr eftir með Svartipétur tapar.",
    ], "Fjölskylduspil"),
    Game(6, "Veiðimaður", 2, 6, 15, [
        "Hver leikmaður fær 5 spil (7 ef þið eruð bara 2). Restin er bunki í miðjunni.",
        "Spyrðu einhvern um gildi sem þú átt sjálf/ur, t.d. „Áttu sjöu?“",
        "Ef viðkomandi á það þarf að láta þig fá öll þau spil og þú mátt spyrja aftur.",
        "Ef ekki er sagt „Veiddu!“ og þú dregur spil úr bunkanum.",
        "Þegar þú átt öll fjögur spilin af einu gildi leggur þú þau niður.",
        "Sá sem á flest fjögurra spila sett í lokin vinnur.",
    ], "Fjölskylduspil"),
    Game(7, "Stríð", 2, 2, 20, [
        "Skiptið stokknum jafnt á milli ykkar. Enginn má skoða spilin sín.",
        "Báðir snúa efsta spilinu sínu upp á sama tíma.",
        "Sá sem á hærra spil tekur bæði spilin og setur þau undir bunkann sinn.",
        "Ef spilin eru jafn há er stríð: hvor leggur 3 spil á hvolf og snýr því fjórða upp. Hærra spilið vinnur allt.",
        "Sá sem eignast öll spilin vinnur.",
    ], "Fjölskylduspil"),
]
