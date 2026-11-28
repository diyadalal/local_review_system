import sqlite3
import os
import shutil

def setup():
    dbFile = "reviewDatabase.db"
     # Checking if there not is a db file in the filepath passed in.
     # This code creates the database and table for it if a db file doesn't exist.
    isNew = not os.path.isfile(dbFile)
    connection = sqlite3.connect("reviewDatabase.db")
    if isNew:
        with open("schema.sql") as t:
            connection.executescript(t.read())
    # starter entries (shared through seed.sql) so the app isn't empty the first time it runs.
    if connection.execute("PRAGMA user_version").fetchone()[0] == 0:
        seedMissing(connection)
        connection.execute("PRAGMA user_version = 1")
    connection.commit()
    connection.close()

def seedMissing(connection):
    # Copies seed data into the db
    if not os.path.isfile("seed.sql"):
        return
    temp = sqlite3.connect(":memory:")
    with open("schema.sql") as t:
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
    cur = connection.cursor()
    items = None
    if type == "Restaurant":
       cur.execute("SELECT * FROM Restaurants")
       items = cur.fetchall()
    elif type == "TV" or type == "TV show":
        cur.execute("SELECT * FROM Shows")
        items = cur.fetchall()
    elif type == "Movie":
        cur.execute("SELECT * FROM Movies")
        items = cur.fetchall()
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
          print("Error inserting into movie table" + e.args[0])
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
         print("Error inserting into restaurant table " + e.args[0])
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
            print("Error inserting into shows table " + e.args[0])
     connection.close()
     return success

def updateMovie(movie_id, name, review, rating, image_filename, filmlength, genre):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
        cur.execute("""UPDATE Movies SET name=?, review=?, rating=?, image_filename=COALESCE(?, image_filename),
                       filmlength=?, genre=? WHERE movie_id=?""",
                    (name, review, rating, image_filename, filmlength, genre, movie_id))
        connection.commit()
        success = cur.rowcount > 0
    except Exception as e:
        print("Error updating movie table " + e.args[0])
    connection.close()
    return success

def updateRestaurant(restaurant_id, name, review, rating, image_filename, address, cuisine):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
        cur.execute("""UPDATE Restaurants SET name=?, review=?, rating=?, image_filename=COALESCE(?, image_filename),
                       address=?, cuisine=? WHERE restaurant_id=?""",
                    (name, review, rating, image_filename, address, cuisine, restaurant_id))
        connection.commit()
        success = cur.rowcount > 0
    except Exception as e:
        print("Error updating restaurant table " + e.args[0])
    connection.close()
    return success

def updateTVShow(show_id, name, review, rating, image_filename, numEps, genre):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    success = False
    try:
        cur.execute("""UPDATE Shows SET name=?, review=?, rating=?, image_filename=COALESCE(?, image_filename),
                       numberOfEpisodes=?, genre=? WHERE show_id=?""",
                    (name, review, rating, image_filename, numEps, genre, show_id))
        connection.commit()
        success = cur.rowcount > 0
    except Exception as e:
        print("Error updating shows table " + e.args[0])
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
        print("Error deleting review" + e.args[0])
    connection.close()
    return success

# ---- Helping Functions ----

def saveImage(path):
    # Copies the image the user picked into the images folder and returns the filename
    if not path:
        return None
    os.makedirs("images", exist_ok=True)
    filename = os.path.basename(path)
    dest = os.path.join("images", filename)
    if os.path.abspath(path) != os.path.abspath(dest):
        base, ext = os.path.splitext(filename)
        n = 1
        while os.path.exists(dest):
            filename = base + "_" + str(n) + ext
            dest = os.path.join("images", filename)
            n += 1
        shutil.copy(path, dest)
    return filename

def addReview(category, data):
    image = saveImage(data.get("image"))
    if category == "Restaurant":
        return addRestaurant(data["name"], data["review"], data["rating"], image, data["Address"], data["Cuisine"])
    elif category == "Movie":
        return addMovie(data["name"], data["review"], data["rating"], image, data["Length"], data["Genre"])
    elif category == "TV" or category == "TV show":
        return addTVShow(data["name"], data["review"], data["rating"], image, int(data["Number of episodes"]), data["Genre"])
    return False

def updateReview(category, review_id, data):
    image = saveImage(data.get("image"))
    if category == "Restaurant":
        return updateRestaurant(review_id, data["name"], data["review"], data["rating"], image, data["Address"], data["Cuisine"])
    elif category == "Movie":
        return updateMovie(review_id, data["name"], data["review"], data["rating"], image, data["Length"], data["Genre"])
    elif category == "TV" or category == "TV show":
        return updateTVShow(review_id, data["name"], data["review"], data["rating"], image, int(data["Number of episodes"]), data["Genre"])
    return False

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
        initial["Length"] = row["filmlength"]
    elif category == "TV" or category == "TV show":
        initial["id"] = row["show_id"]
        initial["Genre"] = row["genre"]
        initial["Number of episodes"] = row["numberOfEpisodes"]
    return initial


# Testing Code
"""def test():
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