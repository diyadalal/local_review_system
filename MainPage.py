
#  References
# general tkinter elements and scrollable listbox: https://www.geeksforgeeks.org/python/python-gui-tkinter/
# switching frames (Make frame for each type):https://www.tutorialspoint.com/article/how-to-switch-between-two-frames-in-tkinter
# responsive sizing: https://medium.com/@anushka25comp/designing-responsive-guis-in-tkinter-b609b6ab7a51
# listbox event handling: https://www.geeksforgeeks.org/python/binding-function-with-double-click-with-tkinter-listbox/
# deleting Frames: https://stackoverflow.com/a/44955479
""" Plan
# 

"""
# Listb
# Select the mode
# get all the reviews
# add button?

# Search 
import tkinter as tk
# this contains more widgets we can use.
from tkinter import ttk
# Using this to display images
from PIL import Image, ImageTk
from Reviews import open_review_form
import Logic

restaurantFrames = {}
movieFrames = {}
tvShowFrames= {}
# These store the database rows for future use after the listbox is displayed.
restaurantRows = None
tvShowRows = None
movieRows = None
# store the rows you get from the search and filter.
currentFrame = None
currentId = None
# You can use these to store filter and search results or add more.
searchListbox = None
filterListbox = None

mode = "Default"

# Runs some query, we get the search results back.
# pack forget the current names list box.
# create a new search listbox from the parent frame.
# pack this to the left and add scrolling behavior

# Undo search
# pack forget the search listbox
# pack the first box.
# update scrolling behavior back to the first box.
# when we filter right, we get some items back in some order. 
# 
# Search for items of filter items, get some dictionary or list back
# Store the items in a new listbox
# pack_forget the origninal listbox before search
# pack and set the scrollbar for the new listbox.

# changing modes.
# When we change modes: destroy the search and filters, set it back to the original.
# pack that forget the original.

# When we add, edit items, delete.
# Reset search or filters back to the original listbox.
# run the update method.


# the update listbox method
# destroy the names listbox and frames for the items.
# call the get items method from the db.
# add the items to a new listbox and frames.
def display(event):
    item = modeDropdown.get()
    print(item)
    global mode
    if item == "Restaurants":
        movieNamesFrame.pack_forget()
        tvshowNamesFrame.pack_forget()
        mode = "Restaurant"
        displayRestaurants()
        moviefilterDropdown.pack_forget()
        TvShowfilterDropdown.pack_forget()
        restaurantfilterDropdown.pack()
    if item == "Movies":
        restaurantNamesFrame.pack_forget()
        tvshowNamesFrame.pack_forget()
        mode = "Movie"
        restaurantfilterDropdown.pack_forget()
        TvShowfilterDropdown.pack_forget()
        displayMovies()
        moviefilterDropdown.pack()
    if item == "TV-shows":
        restaurantNamesFrame.pack_forget()
        movieNamesFrame.pack_forget()
        mode = "TV show"
        restaurantfilterDropdown.pack_forget()
        moviefilterDropdown.pack_forget()
        displayTVShows()
        TvShowfilterDropdown.pack()

# call this method when you make a change in the database (update, edit, delete.)
def updateDisplayItems():
     if mode == "Restaurant":
          displayRestaurants()
     if mode == "Movie":
          displayMovies()
     if mode == "TV show":
          displayTVShows()
def updateListboxItems(event):
    print("Updating items after destroyed!")
    updateDisplayItems()
def selectListboxItem(event):
    global currentFrame
    global currentId
    if currentFrame:
         currentFrame.pack_forget()
    if mode == "Restaurant":
     # gets the current index
        cI = restaurantListbox.curselection()
        if cI != "":
            currentText = restaurantListbox.get(cI)
            print(currentText)
            idString = ""
            # after the id colon, add all the numeric characters to get the id.
            for c in currentText[3:]:
                if c.isdigit():
                    idString += c
                else:
                    break
            id = int(idString)
            print(id)
            currentFrame = restaurantFrames[id]
            currentId = id
            currentFrame.pack()
    if mode == "Movie":
         cI = movieListbox.curselection()
         if cI != "":
            currentText = movieListbox.get(cI)
            print(currentText)
            idString = ""
            # after the id colon, add all the numeric characters to get the id.
            for c in currentText[3:]:
                if c.isdigit():
                    idString += c
                else:
                    break
            id = int(idString)
            currentFrame = movieFrames[id]
            currentId = id
            currentFrame.pack()
    if mode == "TV show":
         cI = tvshowListbox.curselection()
         if cI != "":
            currentText = tvshowListbox.get(cI)
            idString = ""
            # after the id colon, add all the numeric characters to get the id.
            for c in currentText[3:]:
                if c.isdigit():
                    idString += c
                else:
                    break
            id = int(idString)
            print(id)
            currentFrame = tvShowFrames[id]
            currentId = id
            currentFrame.pack()      
def addUpdateListbox():
    # call diya's code
    popUpWindow = tk.Toplevel(mainWindow)
    popUpWindow.transient(mainWindow)  # stay on top of the main window
    popUpWindow.bind('<Destroy>', updateListboxItems)
    open_review_form(popUpWindow, mode)
def editUpdateLisbox():
    # call diya's code
    popUpWindow = tk.Toplevel(mainWindow)
    popUpWindow.transient(mainWindow)  # stay on top of the main window
    popUpWindow.bind('<Destroy>', updateListboxItems)
    open_review_form(popUpWindow, mode, on_submit=print)
def deleteUpdateListbox():
     result = Logic.deleteReview(mode, currentId)
     if(result > 0):
         updateDisplayItems()
def displayRestaurants():
    global currentFrame
    global restaurantListbox
    global searchListbox
    global restaurantFrames
    if currentFrame:
        currentFrame.destroy()
    if searchListbox:
        searchListbox.destroy()
    if filterListbox:
        filterListbox.destroy()
    if restaurantListbox:
        restaurantListbox.destroy()
    if restaurantFrames:
         for id in restaurantFrames:
             restaurantFrames[id].destroy()
    restaurantListbox = tk.Listbox(restaurantNamesFrame, yscrollcommand=restaurantScrollbar.set)
    restaurantScrollbar.configure(command=restaurantListbox.yview)
    # virtual events must be in <<>>> to work.
    restaurantListbox.bind('<<ListboxSelect>>', selectListboxItem)
    restaurantListbox.pack(side="left")
    restaurantNamesFrame.pack()
    restaurantFrames = {}
    global restaurantRows
    restaurantRows = Logic.getReviews("Restaurant")
    if restaurantRows:
        for row in restaurantRows:
            stringItem = "id:" + str(row["restaurant_id"]) + " " + row["name"]
            restaurantListbox.insert("end", stringItem)
            restaurantFrame = tk.Frame(mainWindow, bg="light grey")
            nameLabel = tk.Label(restaurantFrame, text="Name: " + row["name"], bg="light grey", fg="black")
            ratingLabel = tk.Label(restaurantFrame, text="Rating: " + str(row["rating"]), bg="light grey", fg="black")
            reviewLabel = tk.Label(restaurantFrame, text="Review: " + row["review"], bg="light grey", fg="black")
            addressLabel = tk.Label(restaurantFrame, text="Address: " + row["address"], bg="light grey", fg="black")
            cuisineLabel = tk.Label(restaurantFrame, text="Cuisine: " + row["cuisine"], bg="light grey", fg="black")
            # command=lambda: open_review_form(mainWindow, "Restaurant")
            deleteButton = tk.Button(restaurantFrame, text="delete review", bg="light grey", command=deleteUpdateListbox)
            editButton = tk.Button(restaurantFrame, text="edit review", bg="light grey", command=editUpdateLisbox)
            imageLabel = tk.Label(restaurantFrame, text="Image File: " + row["image_filename"], bg="light grey", fg="black")
            restaurantFrames[row["restaurant_id"]] = restaurantFrame
            imageLabel.pack()
            nameLabel.pack()
            ratingLabel.pack()
            reviewLabel.pack()
            addressLabel.pack()
            cuisineLabel.pack()
            addButton.pack(pady="10")
            deleteButton.pack()
            editButton.pack(pady="10")
        addButton.pack(side="bottom")
def displayMovies():
    global currentFrame
    global movieListbox
    global searchListbox
    global movieFrames
    if currentFrame:
            currentFrame.destroy()
    if searchListbox:
            searchListbox.destroy()
    if filterListbox:
            filterListbox.destroy()
    if movieListbox:
            movieListbox.destroy()
    if movieFrames:
            for id in movieFrames:
                 movieFrames[id].destroy()
    movieListbox = tk.Listbox(movieNamesFrame, yscrollcommand=movieScrollbar.set)
    movieScrollbar.configure(command=movieListbox.yview)
        # virtual events must be in <<>>> to work.
    movieListbox.bind('<<ListboxSelect>>', selectListboxItem)
    movieListbox.pack(side="left")
    movieNamesFrame.pack()
    movieFrames = {}
    global movieRows
    movieRows = Logic.getReviews(mode)
    if movieRows:
        for row in movieRows:
            stringItem = "id:" + str(row["movie_id"]) + " " + row["name"]
            movieListbox.insert("end", stringItem)
            movieFrame = tk.Frame(mainWindow, bg="light grey")
            nameLabel = tk.Label(movieFrame, text="Name: " + row["name"], bg="light grey", fg="black")
            ratingLabel = tk.Label(movieFrame, text="Rating: " + str(row["rating"]), bg="light grey", fg="black")
            reviewLabel = tk.Label(movieFrame, text="Review: " + row["review"], bg="light grey", fg="black")
            filmLengthLabel = tk.Label(movieFrame, text="Length: " + row["filmlength"], bg="light grey", fg="black")
            genreLabel = tk.Label(movieFrame, text="Genre: " + row["genre"], bg="light grey", fg="black")
            deleteButton = tk.Button(movieFrame, text="delete review", bg="light grey", command=deleteUpdateListbox)
            editButton = tk.Button(movieFrame, text="edit review", bg="light grey", command=editUpdateLisbox)
            imageLabel = tk.Label(movieFrame, text="Image file: " + row["image_filename"], bg="light grey", fg="black")
            imageLabel.pack()
            nameLabel.pack()
            ratingLabel.pack()
            reviewLabel.pack()
            filmLengthLabel.pack()
            movieFrames[row["movie_id"]] = movieFrame
            genreLabel.pack()
            deleteButton.pack(pady="10")
            editButton.pack(pady="10")
        addButton.pack(side="bottom")
def displayTVShows():
    global currentFrame
    global tvshowListbox
    global searchListbox
    global tvShowFrames
    if currentFrame:
            currentFrame.destroy()
    if searchListbox:
            searchListbox.destroy()
    if filterListbox:
            filterListbox.destroy()
    if tvshowListbox:
            tvshowListbox.destroy()
    if tvShowFrames:
            for id in tvShowFrames:
                    tvShowFrames[id].destroy()
    tvshowListbox = tk.Listbox(tvshowNamesFrame, yscrollcommand=tvshowScrollbar.set)
    tvshowScrollbar.configure(command=tvshowListbox.yview)
        # virtual events must be in <<>>> to work.
    tvshowListbox.bind('<<ListboxSelect>>', selectListboxItem)
    tvshowListbox.pack(side="left")
    tvshowNamesFrame.pack()
    tvShowFrames = {}
    global tvShowRows
    tvShowRows = Logic.getReviews(mode)
    if tvShowRows:
        for row in tvShowRows:
            stringItem = "id:" + str(row["show_id"]) + " " + row["name"]
            tvshowListbox.insert("end", stringItem)
            tvFrame = tk.Frame(mainWindow, bg="light grey")
            nameLabel = tk.Label( tvFrame, text="Name: " + row["name"], bg="light grey", fg="black")
            ratingLabel = tk.Label( tvFrame, text="Rating: " + str(row["rating"]),  bg="light grey", fg="black")
            reviewLabel = tk.Label( tvFrame, text="Review: " + row["review"], bg="light grey", fg="black")
            numberOfEpisodesLabel = tk.Label(tvFrame, text="NumberEps: " + str(row["numberOfEpisodes"]), bg="light grey", fg="black")
            genreLabel = tk.Label( tvFrame, text="Genre: " + row["genre"], bg="light grey", fg="black")
            deleteButton = tk.Button(tvFrame, text="delete review", bg="light grey", command=deleteUpdateListbox)
            editButton = tk.Button( tvFrame, text="edit review", bg="light grey", command=editUpdateLisbox)
            imageLabel = tk.Label(tvFrame, text="Image file: " + row["image_filename"], bg="light grey", fg="black")
            tvShowFrames[row["show_id"]] = tvFrame
            imageLabel.pack()
            nameLabel.pack()
            ratingLabel.pack()
            reviewLabel.pack()
            numberOfEpisodesLabel.pack()
            genreLabel.pack()
            deleteButton.pack()
            editButton.pack(pady="10")
        addButton.pack(side="bottom")
mainWindow = tk.Tk()
Logic.setup()
# This tests if the database code is working from here by adding or deleting some example reviews
#Logic.test()
# this sets starting window size
mainWindow.geometry("800x800")
instructionLabel = tk.Label(mainWindow, text="Please select the dropdown first to see reviews")
instructionLabel.pack()

# mode selector 
modeDropdown = ttk.Combobox(mainWindow, values=["Please Select a mode to see reviews", "Restaurants", "Movies", "TV-shows"], state="readonly")
modeDropdown.set("Please Select a mode to see reviews")

# Important to remember must use: "<<ComboboxSelected>>" string exactly to get event to work.
modeDropdown.bind("<<ComboboxSelected>>", display)
restaurantfilterDropdown = ttk.Combobox(mainWindow, values=["Filter", "Highest/Lowest", "Lowest/Highest", "Range", "Name", "address", "Cuisine"], state="readonly")
restaurantfilterDropdown.set("Filter")
moviefilterDropdown = ttk.Combobox(mainWindow, values=["Filter", "Highest/Lowest", "Lowest/Highest", "Range", "Name", "Genre", "movieLength"], state="readonly")
moviefilterDropdown.set("Filter")
TvShowfilterDropdown = ttk.Combobox(mainWindow, values=["Filter", "Highest/Lowest", "Lowest/Highest", "Range", "Name", "Genre", "numberofEps"], state="readonly")
TvShowfilterDropdown.set("Filter")
modeDropdown.pack()
restaurantfilterDropdown.pack_forget()
moviefilterDropdown.pack_forget()
TvShowfilterDropdown.pack_forget()
# Search bar
searchFrame = tk.Frame(mainWindow)
searchInput = tk.Entry(searchFrame)
button = tk.Button(searchFrame, text="Search")
undoButton = tk.Button(searchFrame, text="Undo Search/Filter")
# fill changes with window size, this is in the horizontal direction.
searchFrame.pack(fill="x")
searchInput.pack(fill="x")
button.pack()
undoButton.pack()

restaurantNamesFrame = tk.Frame(mainWindow, height=100, width=100, bg="light grey")
restaurantScrollbar = tk.Scrollbar(restaurantNamesFrame)
restaurantScrollbar.pack(side="right", fill="y")
# connecting scrollbar to the listbox.
restaurantListbox = tk.Listbox(restaurantNamesFrame, yscrollcommand=restaurantScrollbar.set)
# This changes or scrolls the items we can see in the y direction of the listbox when we drag the scrollbar.
restaurantScrollbar.config(command=restaurantListbox.yview)
restaurantListbox.pack(side="left")

movieNamesFrame = tk.Frame(mainWindow, height=100, width=100, bg="light grey")
movieScrollbar = tk.Scrollbar(movieNamesFrame)
movieScrollbar.pack(side="right", fill="y")
# connecting scrollbar to the listbox.
movieListbox = tk.Listbox(movieNamesFrame, yscrollcommand=movieScrollbar.set)
# This changes or scrolls the items we can see in the y direction of the listbox when we drag the scrollbar.
movieScrollbar.config(command=movieListbox.yview)
movieListbox.pack(side="left")

tvshowNamesFrame = tk.Frame(mainWindow, height=100, width=100, bg="light grey")
tvshowScrollbar = tk.Scrollbar(tvshowNamesFrame)
tvshowScrollbar.pack(side="right", fill="y")
# connecting scrollbar to the listbox.
tvshowListbox = tk.Listbox(tvshowNamesFrame, yscrollcommand=tvshowScrollbar.set)
# This changes or scrolls the items we can see in the y direction of the listbox when we drag the scrollbar.
tvshowScrollbar.config(command=tvshowListbox.yview)
tvshowListbox.pack(side="left")

addButton = tk.Button(mainWindow, text="add review", bg="light grey", command=addUpdateListbox)
# Make the scrollable frame to store the frames
"""canvas = tk.Canvas(mainWindow)
canvas.pack(side="left", fill="both", expand=True)

scrollbar = tk.Scrollbar(mainWindow, orient="vertical", command=canvas.yview)
scrollbar.pack(side="right", fill="y")

#add the scrollbar to canvas
canvas.configure(yscrollcommand=scrollbar.set)
scrollableFrame = tk.Frame(canvas)
# anchor tells us where to start putting elements, nw means top left.
# this puts the frame in the canvas at x=0, y=0 in the canvas.
canvas.create_window((0,0), window=scrollableFrame,  anchor="nw")

# bbox("all") is used to make the scroll area bigger.
scrollableFrame.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))

restaurantFrame = tk.Frame(scrollableFrame, bg="light grey")


tvFrame = tk.Frame(scrollableFrame, bg="light grey")


movieFrame = tk.Frame(scrollableFrame, bg="light grey")"""

"""imageFile = Image.open("./images/restaurantTestImage.jpg")
smallResImage = imageFile.resize((200, 200))
  # there is a bug if this is not globally referenced.
ImagePR = ImageTk.PhotoImage(smallResImage)

imageFile2 = Image.open("./images/movie.jpg")
smallMovieImage = imageFile2.resize((200, 200))
  # there is a bug if this is not globally referenced.
ImagePM = ImageTk.PhotoImage(smallMovieImage)

imageFile3 = Image.open("./images/tv.jpg")
smallTImage = imageFile3.resize((200, 200))
  # there is a bug if this is not globally referenced.
ImagePT = ImageTk.PhotoImage(smallTImage)"""

# this keeps the window open and events are handles

mainWindow.mainloop()









