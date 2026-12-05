import sqlite3
import os
import re
import shutil
import filecmp

def tablesExist(connection):
    names = {r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    return {"Restaurants", "Movies", "Shows"} <= names

def setup():
    connection = sqlite3.connect("reviewDatabase.db")
    try:
        # We check for the tables instead of checking for the file: connect() creates an empty file straight away,
        # so a failed first run would otherwise leave a database without tables that never gets fixed.
        if not tablesExist(connection):
            try:
                with open("schema.sql", encoding="utf-8") as t:
                    connection.executescript(t.read())
            except Exception:
                # there were no tables before, so nothing is lost by starting over on the next run
                connection.close()
                os.remove("reviewDatabase.db")
                raise
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if version < 1:
            seedMissing(connection)
            version = 1
        connection.execute("PRAGMA user_version = " + str(version))
        connection.commit()
    finally:
        connection.close()

def seedMissing(connection):
    # Copies seed data into the db
    if not os.path.isfile("seed.sql"):
        return
    temp = sqlite3.connect(":memory:")
    with open("schema.sql", encoding="utf-8") as t:
        temp.executescript(t.read())
    with open("seed.sql", encoding="utf-8") as t:
        temp.executescript(t.read())
    for table, idColumn in (("Restaurants", "restaurant_id"), ("Movies", "movie_id"), ("Shows", "show_id")):
        columns = [c[1] for c in temp.execute("PRAGMA table_info(" + table + ")") if c[1] != idColumn]
        existing = {r[0] for r in connection.execute("SELECT name FROM " + table)}
        for row in temp.execute("SELECT " + ", ".join(columns) + " FROM " + table):
            if row[0] not in existing:      # columns[0] is "name"
                connection.execute("INSERT INTO " + table + " (" + ", ".join(columns) + ") VALUES ("
                                   + ", ".join("?" * len(columns)) + ")", row)
    temp.close()

def getReviews(type):
    connection = sqlite3.connect("reviewDatabase.db")
    # we can access the columns by name with dictionary with this
    connection.row_factory=sqlite3.Row
    items = None
    try:
        cur = connection.cursor()
        if type == "Restaurant":
            cur.execute("SELECT * FROM Restaurants")
            items = cur.fetchall()
        elif type == "TV" or type == "TV show":
            cur.execute("SELECT * FROM Shows")
            items = cur.fetchall()
        elif type == "Movie":
            cur.execute("SELECT * FROM Movies")
            items = cur.fetchall()
    finally:
        connection.close()
    return items

def addMovie(name,review, rating, image_filename, filmlength, genre):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
          cur.execute("""INSERT INTO Movies (name, review, rating, image_filename, filmlength, genre) VALUES 
                        (?,?,?,?,?,?)""", (name,review, rating, image_filename, filmlength, genre))
          connection.commit()
          success = True
    except Exception as e:
          print("Error inserting into movie table:", e)
    connection.close()
    return success

def addRestaurant(name,review, rating, image_filename, address, cuisine):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
       cur.execute("""INSERT INTO Restaurants (name,review, rating, image_filename, address, cuisine) VALUES
                     (?,?,?,?,?,?)""", (name,review, rating, image_filename, address, cuisine))
       connection.commit()
       success = True
    except Exception as e:
         print("Error inserting into restaurant table:", e)
    connection.close()
    return success

def addTVShow(name, review, rating, image_filename, numEps, genre):
     connection = sqlite3.connect("reviewDatabase.db")
     cur = connection.cursor()
     success = False
     try:
        cur.execute("""INSERT INTO Shows (name,review, rating, image_filename, numberOfEpisodes, genre) VALUES
                     (?,?,?,?,?,?)""", (name,review, rating, image_filename, numEps, genre))
        connection.commit()
        success = True
     except Exception as e:
            print("Error inserting into shows table:", e)
     connection.close()
     return success

def updateMovie(movie_id, name, review, rating, image_filename, filmlength, genre):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
        cur.execute("""UPDATE Movies SET name=?, review=?, rating=?, image_filename=?,
                       filmlength=?, genre=? WHERE movie_id=?""",
                    (name, review, rating, image_filename, filmlength, genre, movie_id))
        connection.commit()
        success = cur.rowcount > 0
    except Exception as e:
        print("Error updating movie table:", e)
    connection.close()
    return success

def updateRestaurant(restaurant_id, name, review, rating, image_filename, address, cuisine):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
        cur.execute("""UPDATE Restaurants SET name=?, review=?, rating=?, image_filename=?,
                       address=?, cuisine=? WHERE restaurant_id=?""",
                    (name, review, rating, image_filename, address, cuisine, restaurant_id))
        connection.commit()
        success = cur.rowcount > 0
    except Exception as e:
        print("Error updating restaurant table:", e)
    connection.close()
    return success

def updateTVShow(show_id, name, review, rating, image_filename, numEps, genre):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
        cur.execute("""UPDATE Shows SET name=?, review=?, rating=?, image_filename=?,
                       numberOfEpisodes=?, genre=? WHERE show_id=?""",
                    (name, review, rating, image_filename, numEps, genre, show_id))
        connection.commit()
        success = cur.rowcount > 0
    except Exception as e:
        print("Error updating shows table:", e)
    connection.close()
    return success

def deleteReview(type, id):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
        if type == "Restaurant":
            cur.execute("DELETE FROM Restaurants WHERE restaurant_id=?", (id,))
            connection.commit()
        elif type == "TV" or type == "TV show":
            cur.execute("DELETE FROM Shows WHERE show_id=?", (id,))
            connection.commit()
        elif type == "Movie":
            cur.execute("DELETE FROM Movies WHERE movie_id=?", (id,))
            connection.commit()
        success = cur.rowcount > 0
    except Exception as e:
        print("Error deleting review:", e)
    connection.close()
    return success

# ---- Helping Functions ----

def saveImage(path):
    # Copies the image the user picked into the images folder
    # Returns (filename, created). created is True only when a new file was copied, so a failed save can undo it
    # No image gives an empty filename
    if not path:
        return "", False
    os.makedirs("images", exist_ok=True)
    filename = os.path.basename(path)
    if os.path.abspath(path) == os.path.abspath(os.path.join("images", filename)):
        return filename, False      # already in the images folder (editing without changing the image)
    base, ext = os.path.splitext(filename)
    n = 1
    while True:
        dest = os.path.join("images", filename)
        if not os.path.exists(dest):
            shutil.copy(path, dest)
            return filename, True
        if filecmp.cmp(path, dest, shallow=False):
            return filename, False  # the same picture is already stored, so reuse it
        filename = base + "_" + str(n) + ext
        n += 1

def removeImage(filename):
    try:
        os.remove(os.path.join("images", filename))
    except OSError:
        pass

def parseLength(value):
    # Stores length as whole minutes so it can be sorted and filtered.
    text = str(value).strip().lower()
    minutes = None
    m = re.fullmatch(r"(\d+):(\d{1,2})", text)
    if m:
        minutes = int(m.group(1)) * 60 + int(m.group(2))
    else:
        m = re.fullmatch(r"(\d+)\s*(?:m|min|mins|minute|minutes)?", text)
        if m:
            minutes = int(m.group(1))
        else:
            m = re.fullmatch(r"(\d+)\s*(?:h|hr|hrs|hour|hours)(?:\s*(\d+)\s*(?:m|min|mins|minute|minutes)?)?", text)
            if m:
                minutes = int(m.group(1)) * 60 + int(m.group(2) or 0)
    if minutes is None or minutes <= 0:
        return None
    return minutes

def formatLength(value):
    # Converts minutes to text for display
    minutes = parseLength(value)
    if minutes is None:
        return str(value)
    hours, rest = divmod(minutes, 60)
    if hours and rest:
        return str(hours) + "h " + str(rest) + "min"
    if hours:
        return str(hours) + "h"
    return str(rest) + " min"


def addReview(category, data):
    if category == "Movie":
        length = parseLength(data["Length"])
        if length is None:
            return False
    try:
        image, created = saveImage(data.get("image"))
    except OSError as e:
        print("Error saving image:", e)
        return False
    ok = False
    if category == "Restaurant":
        ok = addRestaurant(data["name"], data["review"], data["rating"], image, data["Address"], data["Cuisine"])
    elif category == "Movie":
        ok = addMovie(data["name"], data["review"], data["rating"], image, length, data["Genre"])
    elif category == "TV" or category == "TV show":
        ok = addTVShow(data["name"], data["review"], data["rating"], image, int(data["Number of episodes"]), data["Genre"])
    if not ok and created:
        removeImage(image)      # the db write failed, so don't leave the copied picture behind
    return ok

def updateReview(category, review_id, data):
    if category == "Movie":
        length = parseLength(data["Length"])
        if length is None:
            return False
    try:
        image, created = saveImage(data.get("image"))
    except OSError as e:
        print("Error saving image:", e)
        return False
    ok = False
    if category == "Restaurant":
        ok = updateRestaurant(review_id, data["name"], data["review"], data["rating"], image, data["Address"], data["Cuisine"])
    elif category == "Movie":
        ok = updateMovie(review_id, data["name"], data["review"], data["rating"], image, length, data["Genre"])
    elif category == "TV" or category == "TV show":
        ok = updateTVShow(review_id, data["name"], data["review"], data["rating"], image, int(data["Number of episodes"]), data["Genre"])
    if not ok and created:
        removeImage(image)
    return ok

def rowToForm(category, row):
    initial = {"name": row["name"], "rating": row["rating"], "review": row["review"]}
    if row["image_filename"]:
        initial["image"] = os.path.join("images", row["image_filename"])
    if category == "Restaurant":
        initial["id"] = row["restaurant_id"]
        initial["Address"] = row["address"]
        initial["Cuisine"] = row["cuisine"]
    elif category == "Movie":
        initial["id"] = row["movie_id"]
        initial["Genre"] = row["genre"]
        initial["Length"] = str(row["filmlength"])
    elif category == "TV" or category == "TV show":
        initial["id"] = row["show_id"]
        initial["Genre"] = row["genre"]
        initial["Number of episodes"] = row["numberOfEpisodes"]
    return initial

def filterReviews(category, property_name, value):
    connection = sqlite3.connect("reviewDatabase.db")
    connection.row_factory = sqlite3.Row
    cur = connection.cursor()

    # Allowed properties for each category
    filters = {
        "Restaurant": {
            "name": ("Restaurants", "name", "text"),
            "cuisine": ("Restaurants", "cuisine", "text"),
            "address": ("Restaurants", "address", "text"),
            "rating": ("Restaurants", "rating", "number")
        },

        "Movie": {
            "name": ("Movies", "name", "text"),
            "genre": ("Movies", "genre", "text"),
            "filmlength": ("Movies", "filmlength", "text"),
            "rating": ("Movies", "rating", "number")
        },

        "TV": {
            "name": ("Shows", "name", "text"),
            "genre": ("Shows", "genre", "text"),
            "numberOfEpisodes": (
                "Shows", "numberOfEpisodes", "number"
            ),
            "rating": ("Shows", "rating", "number")
        },

        "TV show": {
            "name": ("Shows", "name", "text"),
            "genre": ("Shows", "genre", "text"),
            "numberOfEpisodes": (
                "Shows", "numberOfEpisodes", "number"
            ),
            "rating": ("Shows", "rating", "number")
        }
    }

    # Check whether the requested property is supported
    if category not in filters or property_name not in filters[category]:
        connection.close()
        return []

    table, column, data_type = filters[category][property_name]

    # Text properties use partial, case-insensitive matching
    if data_type == "text":
        query = (
            f"SELECT * FROM {table} "
            f"WHERE LOWER({column}) LIKE LOWER(?)"
        )
        cur.execute(query, ("%" + str(value) + "%",))

    # Numeric properties use exact matching
    else:
        try:
            value = int(value)
        except (ValueError, TypeError):
            connection.close()
            return []

        query = f"SELECT * FROM {table} WHERE {column} = ?"
        cur.execute(query, (value,))

    results = cur.fetchall()
    connection.close()

    return results

def getReviewById(category, review_id):
    connection = sqlite3.connect("reviewDatabase.db")
    connection.row_factory = sqlite3.Row
    cur = connection.cursor()

    if category == "Restaurant":
        cur.execute(
            "SELECT * FROM Restaurants WHERE restaurant_id = ?",
            (review_id,)
        )

    elif category == "Movie":
        cur.execute(
            "SELECT * FROM Movies WHERE movie_id = ?",
            (review_id,)
        )

    elif category == "TV" or category == "TV show":
        cur.execute(
            "SELECT * FROM Shows WHERE show_id = ?",
            (review_id,)
        )

    else:
        connection.close()
        return None

    review = cur.fetchone()
    connection.close()

    return review

"""
# Testing Code
def test():
    addMovie("Avengers", "Nice Movie!", 10, "avengers.jpg", "2hr10min", "Action")
    addMovie("TacosM", "Nice Movie!", 10, "tacosM.jpg", "2hr10min", "Action")
    addMovie("MysteryM", "Nice Movie!", 10, "tacosM.jpg", "2hr10min", "MysteryM")

    addRestaurant("Mike's", "Nice Restaurant!", 10, "Mike's.jpg", "123 W Street, San Jose, CA", "Italian")
    addRestaurant("Rao's", "Nice Restaurant!", 10, "Mike's.jpg", "123 E Street, San Jose, CA", "Indian")   
    addRestaurant("NagoyaSushi", "Nice Restaurant!", 10, "Mike's.jpg", "123 E Street, San Jose, CA", "Japanese")   

    addTVShow("Breaking Bad", "Nice Show!", 10, "breakingBad.jpg", 100, "Comedy")
    addTVShow("Avatar the last Airbender", "Nice Show!", 10, "avatarLast.jpg", 50, "Animated")
    addTVShow("BadShow", "Nice Show!", 1, "badShoq.jpg", 50, "Animated")
    deleteReview("Movie", 2)
    deleteReview("TV", 2)

Resresults = getReviews("Restaurant")
for res in Resresults:
     ratingStr = str(res["rating"])
     print(str(res["restaurant_id"]) + " " + res["name"] + " " + res["review"] + " " + ratingStr + " " + res["address"] + " " + res["cuisine"])

TvResults = getReviews("TV")
for tv in TvResults:
    print(str(tv["show_id"]) + " " + tv["name"] + " "  + tv["review"] + " " + str(tv["rating"]) + " " + str(tv["numberOfEpisodes"]) + " " + tv["genre"])

MovieResults = getReviews("Movie")
for movie in MovieResults:
    print(str(movie["movie_id"]) + " " + movie["name"] + " "  + movie["review"] + " " + str(movie["rating"]) + " " + movie["filmlength"] +  " " + movie["genre"])"""

