import sqlite3
import os
def setup():
    dbFile = "reviewDatabase.db"
     # Checking if there not is a db file in the filepath passed in.
     # This code creates the database and table for it if a db file doesn't exist.
    if not os.path.isfile(dbFile):
        connection = sqlite3.connect("reviewDatabase.db")
        with open("schema.sql") as t:
            connection.executescript(t.read())
        connection.commit()
        connection.close()
def getReviews(type):
    connection = sqlite3.connect("reviewDatabase.db")
    # we can access the columns by name with dictionary with this
    connection.row_factory=sqlite3.Row
    cur = connection.cursor()
    items = None
    if type == "Restaurant":
       cur.execute("SELECT * FROM Restaurants")
       items = cur.fetchall()
    elif type == "TV":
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
    try:
          cur.execute("""INSERT INTO Movies (name, review, rating, image_filename, filmlength, genre) VALUES 
                        (?,?,?,?,?,?)""", (name,review, rating, image_filename, filmlength, genre))
          connection.commit()
    except Exception as e:
          print("Error inserting into movie table" + e.args[0])
    connection.close()
def addRestaurant(name,review, rating, image_filename, address, cuisine):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    try:
       cur.execute("""INSERT INTO Restaurants (name,review, rating, image_filename, address, cuisine) VALUES
                     (?,?,?,?,?,?)""", (name,review, rating, image_filename, address, cuisine))
       connection.commit()
    except Exception as e:
         print("Error inserting into restaurant table " + e.args[0])
    connection.close()
def addTVShow(name, review, rating, image_filename, numEps, genre):
     connection = sqlite3.connect("reviewDatabase.db")
     cur = connection.cursor()
     try:
        cur.execute("""INSERT INTO Shows (name,review, rating, image_filename, numberOfEpisodes, genre) VALUES
                     (?,?,?,?,?,?)""", (name,review, rating, image_filename, numEps, genre))
        connection.commit()
     except Exception as e:
            print("Error inserting into shows table " + e.args[0])
     connection.close()
def deleteReview(type, id):
    connection = sqlite3.connect("reviewDatabase.db")
    cur = connection.cursor()
    try:
        if type == "Restaurant":
            cur.execute("DELETE FROM Restaurants WHERE restaurant_id=?", (id,))
            connection.commit()
        elif type == "TV":
            cur.execute("DELETE FROM Shows WHERE show_id=?", (id,))
            connection.commit()
        elif type == "Movie":
            cur.execute("DELETE FROM Movies WHERE movie_id=?", (id,))
            connection.commit()
    except Exception as e:
        print("Error deleting review" + e.args[0])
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













