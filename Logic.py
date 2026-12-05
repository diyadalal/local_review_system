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

# ---- Searching and Filtering ----

# filterable columns per category and their corresponding database column names
SEARCH_TABLES = {
    "Restaurant": ("Restaurants", "restaurant_id", {"Name": "name", "Address": "address", "Cuisine": "cuisine"}, {}),
    "Movie": ("Movies", "movie_id", {"Name": "name", "Genre": "genre"}, {"Movie Length": "filmlength"}),
    "TV show": ("Shows", "show_id", {"Name": "name", "Genre": "genre"}, {"Number of Episodes": "numberOfEpisodes"}),
}
# sort oldest/newest based on database id
SORT_DIRECTIONS = {"Oldest First": "ASC", "Newest First": "DESC"}

def parseRange(text, parseValue, what):
    #turn input text into a range or number to filter for
    parts = re.split(r"\s*(?:-|\u2013|\u2014|\bto\b)\s*", text.strip().lower())
    if len(parts) > 2 or not any(parts):
        raise ValueError("Enter " + what + " as a single value or a range, e.g. 7-9.")
    values = []
    for part in parts:
        if part == "":
            values.append(None)
            continue
        value = parseValue(part)
        if value is None:
            raise ValueError("Could not read \"" + part + "\" as " + what + ".")
        values.append(value)
    if len(values) == 1:
        return values[0], values[0]
    low, high = values
    if low is not None and high is not None and low > high:
        low, high = high, low
    return low, high

def parseWholeNumber(text):
    return int(text) if re.fullmatch(r"\d+", text) else None

def filterReviews(category, text="", filterMode="Name"):
    # Returns the rows for a category, matching the search text and sorted by the chosen filter option.
    # Raises ValueError when the text can't be understood for the chosen option.
    if category == "TV":
        category = "TV show"
    if category not in SEARCH_TABLES:
        return []
    table, idColumn, textColumns, numberColumns = SEARCH_TABLES[category]
    text = (text or "").strip()
    where, params, order = [], [], ""

    def addRange(column, low, high):
        if low is not None:
            where.append("CAST(" + column + " AS INTEGER) >= ?")
            params.append(low)
        if high is not None:
            where.append("CAST(" + column + " AS INTEGER) <= ?")
            params.append(high)

    def addText(column):
        # escape % and _ so they are matched literally
        escaped = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        where.append("LOWER(" + column + ") LIKE LOWER(?) ESCAPE '\\'")
        params.append("%" + escaped + "%")

    if filterMode == "Range":
        if text:
            def parseRating(piece):
                value = parseWholeNumber(piece)
                return value if value is not None and 0 <= value <= 10 else None
            addRange("rating", *parseRange(text, parseRating, "a rating from 0 to 10"))
    elif filterMode in numberColumns:
        if text:
            if filterMode == "Movie Length":
                addRange(numberColumns[filterMode], *parseRange(text, parseLength, "a length (e.g. 90, 2h or 1h30m)"))
            else:
                addRange(numberColumns[filterMode], *parseRange(text, parseWholeNumber, "a number of episodes"))
    elif filterMode in textColumns:
        if text:
            addText(textColumns[filterMode])
    else:
        # one of the sort options: the search box still searches the name
        if text:
            addText("name")
        if filterMode in SORT_DIRECTIONS:
            order = " ORDER BY " + idColumn + " " + SORT_DIRECTIONS[filterMode]

    query = "SELECT * FROM " + table
    if where:
        query += " WHERE " + " AND ".join(where)
    query += order

    connection = sqlite3.connect("reviewDatabase.db")
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute(query, params).fetchall()
    finally:
        connection.close()


