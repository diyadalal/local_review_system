#  References
# general tkinter elements and scrollable listbox: https://www.geeksforgeeks.org/python/python-gui-tkinter/
# switching frames (Make frame for each type):https://www.tutorialspoint.com/article/how-to-switch-between-two-frames-in-tkinter
# responsive sizing: https://medium.com/@anushka25comp/designing-responsive-guis-in-tkinter-b609b6ab7a51
# listbox event handling: https://www.geeksforgeeks.org/python/binding-function-with-double-click-with-tkinter-listbox/
# deleting Frames: https://stackoverflow.com/a/44955479
""" 
Home page with cards for each category, and the browse page with search bar, list of names and details.
Each card maps to a page for that review category. 
"""
import os
import tkinter as tk
# this contains more widgets we can use.
from tkinter import ttk
# Using this to display images
from PIL import Image, ImageTk
from Reviews import delete_review, open_review_form
import Logic

# Style components used for the UI
FONT = "Helvetica"
BG = "#202124"        # window
CARD = "#2f3138"      # panels, list, details
FIELD = "#3d4049"     # buttons, entry, dropdowns
ACCENT = "#3f39b6"
TEXT = "#e8eef9"
MUTED = "#aab2c0"
BORDER = "#3d4049"
LISTBOX_STYLE = dict(width=30, font=(FONT, 12), bg=CARD, fg=TEXT, relief="flat", borderwidth=0,
                     highlightthickness=0, activestyle="none", exportselection=False,
                     selectbackground=ACCENT, selectforeground="white")

# Sizes for the details panel
IMAGE_SIZE = 280                  # image size
TITLE_FONT = (FONT, 20, "bold")
DETAIL_FONT = (FONT, 12)
WRAP = 500                        # width for text to wrap

restaurantFrames = {}
movieFrames = {}
tvShowFrames= {}
# These store the database rows for future use after the listbox is displayed.
restaurantRows = None
tvShowRows = None
movieRows = None
# The database id of each listbox row, in the same order as the rows (so we never have to read ids out of the text).
restaurantIds = []
movieIds = []
tvShowIds = []
# store the rows you get from the search and filter.
currentFrame = None
currentId = None
# You can use these to store filter and search results or add more.
searchListbox = None
filterListbox = None

mode = "Default"

# The search text and filter option currently applied to the list (kept when you add, edit or delete a review)
appliedText = ""
appliedMode = "Name"
FIELD_HINTS = {
    "Range": "Type a rating range such as 7-9 (or one number), then press Search.",
    "Movie Length": "Type a length such as 2h, 90-120 or 1h30m-2h30m, then press Search.",
    "Number of Episodes": "Type a number or a range such as 10-30, then press Search.",
}

def display(event):
    item = modeDropdown.get()
    global mode
    if item in ("Restaurants", "Movies", "TV-shows"):
        resetSearch()
        homeFrame.pack_forget()
        browseFrame.pack(fill="both", expand=True, padx=28, pady=22)
        addButton.pack(side="right", padx=(0, 12))
    else:
        #Home Page
        browseFrame.pack_forget()
        addButton.pack_forget()
        homeFrame.pack(fill="both", expand=True, padx=28, pady=22)
        mode = "Home"
    if item == "Restaurants":
        movieNamesFrame.pack_forget()
        tvshowNamesFrame.pack_forget()
        mode = "Restaurant"
        displayRestaurants()
        moviefilterDropdown.pack_forget()
        TvShowfilterDropdown.pack_forget()
        restaurantfilterDropdown.pack(side="left", padx=(8, 0))
    if item == "Movies":
        restaurantNamesFrame.pack_forget()
        tvshowNamesFrame.pack_forget()
        mode = "Movie"
        restaurantfilterDropdown.pack_forget()
        TvShowfilterDropdown.pack_forget()
        displayMovies()
        moviefilterDropdown.pack(side="left", padx=(8, 0))
    if item == "TV-shows":
        restaurantNamesFrame.pack_forget()
        movieNamesFrame.pack_forget()
        mode = "TV show"
        restaurantfilterDropdown.pack_forget()
        moviefilterDropdown.pack_forget()
        displayTVShows()
        TvShowfilterDropdown.pack(side="left", padx=(8, 0))

def openMode(item):
    # used by the home page cards and the title to jump to a mode
    modeDropdown.set(item)
    display(None)

# call this method when you make a change in the database (update, edit, delete.)
def updateDisplayItems():
     keepId = currentId
     if mode == "Restaurant":
          displayRestaurants()
     if mode == "Movie":
          displayMovies()
     if mode == "TV show":
          displayTVShows()
     reselectItem(keepId)
     
def reselectItem(id):
    # after the list is rebuilt, select the same item again (if it still exists) so its details stay visible
    global currentId
    if id is None:
        return
    if mode == "Restaurant":
        listbox, ids = restaurantListbox, restaurantIds
    elif mode == "Movie":
        listbox, ids = movieListbox, movieIds
    elif mode == "TV show":
        listbox, ids = tvshowListbox, tvShowIds
    else:
        return
    if id in ids:
        index = ids.index(id)
        listbox.selection_set(index)
        listbox.see(index)
        selectListboxItem(None)
    else:
        currentId = None      # it was deleted

def fetchRows():
    # the rows for the current category, with the applied search, filter and sort
    return Logic.filterReviews(mode, appliedText, appliedMode)

def getFilterDropdown():
    return {"Restaurant": restaurantfilterDropdown, "Movie": moviefilterDropdown,
            "TV show": TvShowfilterDropdown}.get(mode)

def setStatus(text, error=False):
    resultLabel.config(text=text, fg="#ff8a80" if error else MUTED)

def applySearch(event=None):
    # runs when you search or pick an option in the filter dropdown
    global appliedText, appliedMode
    dropdown = getFilterDropdown()
    if dropdown is None:
        return
    text = searchInput.get().strip()
    choice = dropdown.get()
    try:
        rows = Logic.filterReviews(mode, text, choice)     # checked first so a bad range doesn't wipe the list
    except ValueError as e:
        setStatus(str(e), error=True)
        return
    appliedText, appliedMode = text, choice
    updateDisplayItems()
    if not text and choice in FIELD_HINTS:
        setStatus(FIELD_HINTS[choice])
    elif not text and choice == "Name":
        setStatus("")
    elif not text and choice not in Logic.SORT_DIRECTIONS:
        setStatus("Type what to match in " + choice.lower() + ", then press Search.")
    elif not rows:
        setStatus("No matches.")
    else:
        setStatus(str(len(rows)) + (" result" if len(rows) == 1 else " results"))

def resetSearch():
    # clears the search box, the filter options and the status line (does not redraw the list)
    global appliedText, appliedMode
    appliedText = ""
    appliedMode = "Name"
    searchInput.delete(0, "end")
    for dropdown in (restaurantfilterDropdown, moviefilterDropdown, TvShowfilterDropdown):
        dropdown.set("Name")
    setStatus("")

def undoSearch():
    resetSearch()
    if mode in ("Restaurant", "Movie", "TV show"):
        updateDisplayItems()

def selectListboxItem(event):
    global currentFrame
    global currentId
    if mode == "Restaurant":
        cI = restaurantListbox.curselection()
        if cI:
            if currentFrame:
                currentFrame.pack_forget()
            id = restaurantIds[cI[0]]
            currentFrame = restaurantFrames[id]
            currentId = id
            currentFrame.pack(fill="both", expand=True, padx=24, pady=20)
    if mode == "Movie":
        cI = movieListbox.curselection()
        if cI:
            if currentFrame:
                currentFrame.pack_forget()
            id = movieIds[cI[0]]
            currentFrame = movieFrames[id]
            currentId = id
            currentFrame.pack(fill="both", expand=True, padx=24, pady=20)
    if mode == "TV show":
        cI = tvshowListbox.curselection()
        if cI:
            if currentFrame:
                currentFrame.pack_forget()
            id = tvShowIds[cI[0]]
            currentFrame = tvShowFrames[id]
            currentId = id
            currentFrame.pack(fill="both", expand=True, padx=24, pady=20)

def getCurrentRow():
    # the database row for the item selected in the listbox
    rows = {"Restaurant": restaurantRows, "Movie": movieRows, "TV show": tvShowRows}[mode]
    idColumn = {"Restaurant": "restaurant_id", "Movie": "movie_id", "TV show": "show_id"}[mode]
    for row in rows or []:
        if row[idColumn] == currentId:
            return row
    return None      

def addUpdateListbox():
    # call diya's code
    popUpWindow = tk.Toplevel(mainWindow)
    popUpWindow.transient(mainWindow)  # stay on top of the main window
    open_review_form(popUpWindow, mode, on_submit=lambda data: updateDisplayItems())

def editUpdateListbox():
    # call diya's code
    row = getCurrentRow()
    if row is None:
        return
    popUpWindow = tk.Toplevel(mainWindow)
    popUpWindow.transient(mainWindow)  # stay on top of the main window
    open_review_form(popUpWindow, mode, on_submit=lambda data: updateDisplayItems(),initial=Logic.rowToForm(mode, row))

def deleteUpdateListbox():
    row = getCurrentRow()
    if row is None:
        return
    delete_review(mainWindow, mode, currentId, row["name"], on_deleted=updateDisplayItems)

def makeImageLabel(parent, filename):
    # the picture if there is one, otherwise a grey "No image" box
    try:
        img = Image.open(os.path.join("images", filename or ""))
        img.thumbnail((IMAGE_SIZE, IMAGE_SIZE))
        photo = ImageTk.PhotoImage(img)
        label = tk.Label(parent, image=photo, bg=CARD)
        label.image = photo      # there is a bug if this is not referenced
        return label
    except Exception:
        return tk.Label(parent, text="No image", font=DETAIL_FONT, width=34, height=14, bg=BG, fg=MUTED)

def displayRestaurants():
    global currentFrame
    global restaurantListbox
    global searchListbox
    global restaurantFrames
    global restaurantIds
    global currentId
    if currentFrame:
        currentFrame.destroy()
        currentFrame = None
    currentId = None
    if searchListbox:
        searchListbox.destroy()
    if filterListbox:
        filterListbox.destroy()
    if restaurantListbox:
        restaurantListbox.destroy()
    if restaurantFrames:
         for id in restaurantFrames:
             restaurantFrames[id].destroy()
    restaurantListbox = tk.Listbox(restaurantNamesFrame, yscrollcommand=restaurantScrollbar.set, **LISTBOX_STYLE)
    restaurantScrollbar.configure(command=restaurantListbox.yview)
    # virtual events must be in <<>>> to work.
    restaurantListbox.bind('<<ListboxSelect>>', selectListboxItem)
    restaurantListbox.pack(side="left", fill="both", expand=True)
    restaurantNamesFrame.pack(fill="both", expand=True)
    restaurantFrames = {}
    restaurantIds = []
    global restaurantRows
    restaurantRows = fetchRows()
    if restaurantRows:
        for row in restaurantRows:
            stringItem = row["name"]
            restaurantIds.append(row["restaurant_id"])
            restaurantListbox.insert("end", stringItem)
            restaurantFrame = tk.Frame(detailPane, bg=CARD)
            nameLabel = tk.Label(restaurantFrame, text=row["name"], font=TITLE_FONT, wraplength=WRAP, justify="left", bg=CARD, fg=TEXT)
            ratingLabel = tk.Label(restaurantFrame, text="Rating: " + str(row["rating"]), font=DETAIL_FONT, bg=CARD, fg=TEXT)
            reviewLabel = tk.Label(restaurantFrame, text="Review: " + row["review"], wraplength=WRAP, justify="left", font=DETAIL_FONT, bg=CARD, fg=TEXT)
            addressLabel = tk.Label(restaurantFrame, text="Address: " + row["address"], wraplength=WRAP, justify="left", font=DETAIL_FONT, bg=CARD, fg=TEXT)
            cuisineLabel = tk.Label(restaurantFrame, text="Cuisine: " + row["cuisine"], font=DETAIL_FONT, bg=CARD, fg=TEXT)
            deleteButton = ttk.Button(restaurantFrame, text="Delete Review", command=deleteUpdateListbox)
            editButton = ttk.Button(restaurantFrame, text="Edit Review", style="Accent.TButton", command=editUpdateListbox)
            imageLabel = makeImageLabel(restaurantFrame, row["image_filename"])
            restaurantFrames[row["restaurant_id"]] = restaurantFrame
            imageLabel.pack(anchor="w", pady=(0, 12))
            nameLabel.pack(anchor="w")
            ratingLabel.pack(anchor="w", pady=3)
            reviewLabel.pack(anchor="w", pady=3)
            addressLabel.pack(anchor="w", pady=3)
            cuisineLabel.pack(anchor="w", pady=3)
            deleteButton.pack(anchor="w", pady=(18, 6))
            editButton.pack(anchor="w", pady=(0, 10))

def displayMovies():
    global currentFrame
    global movieListbox
    global searchListbox
    global movieFrames
    global movieIds
    global currentId
    if currentFrame:
            currentFrame.destroy()
            currentFrame = None
    currentId = None
    if searchListbox:
            searchListbox.destroy()
    if filterListbox:
            filterListbox.destroy()
    if movieListbox:
            movieListbox.destroy()
    if movieFrames:
            for id in movieFrames:
                 movieFrames[id].destroy()
    movieListbox = tk.Listbox(movieNamesFrame, yscrollcommand=movieScrollbar.set, **LISTBOX_STYLE)
    movieScrollbar.configure(command=movieListbox.yview)
    # virtual events must be in <<>>> to work.
    movieListbox.bind('<<ListboxSelect>>', selectListboxItem)
    movieListbox.pack(side="left", fill="both", expand=True)
    movieNamesFrame.pack(fill="both", expand=True)
    movieFrames = {}
    movieIds = []
    global movieRows
    movieRows = fetchRows()
    if movieRows:
        for row in movieRows:
            stringItem = row["name"]
            movieIds.append(row["movie_id"])
            movieListbox.insert("end", stringItem)
            movieFrame = tk.Frame(detailPane, bg=CARD)
            nameLabel = tk.Label(movieFrame, text=row["name"], font=TITLE_FONT, wraplength=WRAP, justify="left", bg=CARD, fg=TEXT)
            ratingLabel = tk.Label(movieFrame, text="Rating: " + str(row["rating"]), font=DETAIL_FONT, bg=CARD, fg=TEXT)
            reviewLabel = tk.Label(movieFrame, text="Review: " + row["review"], wraplength=WRAP, justify="left", font=DETAIL_FONT, bg=CARD, fg=TEXT)
            filmLengthLabel = tk.Label(movieFrame, text="Length: " + Logic.formatLength(row["filmlength"]), font=DETAIL_FONT, bg=CARD, fg=TEXT)
            genreLabel = tk.Label(movieFrame, text="Genre: " + row["genre"], font=DETAIL_FONT, bg=CARD, fg=TEXT)
            deleteButton = ttk.Button(movieFrame, text="Delete Review", command=deleteUpdateListbox)
            editButton = ttk.Button(movieFrame, text="Edit Review", style="Accent.TButton", command=editUpdateListbox)
            imageLabel = makeImageLabel(movieFrame, row["image_filename"])
            imageLabel.pack(anchor="w", pady=(0, 12))
            nameLabel.pack(anchor="w")
            ratingLabel.pack(anchor="w", pady=3)
            reviewLabel.pack(anchor="w", pady=3)
            filmLengthLabel.pack(anchor="w", pady=3)
            movieFrames[row["movie_id"]] = movieFrame
            genreLabel.pack(anchor="w", pady=3)
            deleteButton.pack(anchor="w", pady=(18, 6))
            editButton.pack(anchor="w", pady=(0, 10))

def displayTVShows():
    global currentFrame
    global tvshowListbox
    global searchListbox
    global tvShowFrames
    global tvShowIds
    global currentId
    if currentFrame:
            currentFrame.destroy()
            currentFrame = None
    currentId = None
    if searchListbox:
            searchListbox.destroy()
    if filterListbox:
            filterListbox.destroy()
    if tvshowListbox:
            tvshowListbox.destroy()
    if tvShowFrames:
            for id in tvShowFrames:
                    tvShowFrames[id].destroy()
    tvshowListbox = tk.Listbox(tvshowNamesFrame, yscrollcommand=tvshowScrollbar.set, **LISTBOX_STYLE)
    tvshowScrollbar.configure(command=tvshowListbox.yview)
    # virtual events must be in <<>>> to work.
    tvshowListbox.bind('<<ListboxSelect>>', selectListboxItem)
    tvshowListbox.pack(side="left", fill="both", expand=True)
    tvshowNamesFrame.pack(fill="both", expand=True)
    tvShowFrames = {}
    tvShowIds = []
    global tvShowRows
    tvShowRows = fetchRows()
    if tvShowRows:
        for row in tvShowRows:
            stringItem = row["name"]
            tvShowIds.append(row["show_id"])
            tvshowListbox.insert("end", stringItem)
            tvFrame = tk.Frame(detailPane, bg=CARD)
            nameLabel = tk.Label( tvFrame, text=row["name"], font=TITLE_FONT, wraplength=WRAP, justify="left", bg=CARD, fg=TEXT)
            ratingLabel = tk.Label( tvFrame, text="Rating: " + str(row["rating"]),  font=DETAIL_FONT, bg=CARD, fg=TEXT)
            reviewLabel = tk.Label( tvFrame, text="Review: " + row["review"], wraplength=WRAP, justify="left", font=DETAIL_FONT, bg=CARD, fg=TEXT)
            numberOfEpisodesLabel = tk.Label(tvFrame, text="Number of Episodes: " + str(row["numberOfEpisodes"]), font=DETAIL_FONT, bg=CARD, fg=TEXT)
            genreLabel = tk.Label( tvFrame, text="Genre: " + row["genre"], font=DETAIL_FONT, bg=CARD, fg=TEXT)
            deleteButton = ttk.Button(tvFrame, text="Delete Review", command=deleteUpdateListbox)
            editButton = ttk.Button( tvFrame, text="Edit Review", style="Accent.TButton", command=editUpdateListbox)
            imageLabel = makeImageLabel(tvFrame, row["image_filename"])
            tvShowFrames[row["show_id"]] = tvFrame
            imageLabel.pack(anchor="w", pady=(0, 12))
            nameLabel.pack(anchor="w")
            ratingLabel.pack(anchor="w", pady=3)
            reviewLabel.pack(anchor="w", pady=3)
            numberOfEpisodesLabel.pack(anchor="w", pady=3)
            genreLabel.pack(anchor="w", pady=3)
            deleteButton.pack(anchor="w", pady=(18, 6))
            editButton.pack(anchor="w", pady=(0, 10))

mainWindow = tk.Tk()
Logic.setup()
# this sets starting window size
mainWindow.geometry("1000x800")
mainWindow.title("Review Hub")
mainWindow.minsize(820, 600)
mainWindow.configure(bg=BG)

#ttk styles
style = ttk.Style()
style.theme_use("clam")
style.configure(".", background=CARD, foreground=TEXT, font=(FONT, 11))
style.configure("TButton", padding=(12, 6), background=FIELD, foreground=TEXT, borderwidth=0, focusthickness=0)
style.map("TButton", background=[("active", "#4d515c")])
style.configure("Accent.TButton", background=ACCENT, foreground="white")
style.map("Accent.TButton", background=[("active", "#4338ca")])
style.configure("TEntry", fieldbackground=FIELD, foreground=TEXT, insertcolor=TEXT, padding=5)
style.configure("TCombobox", fieldbackground=FIELD, foreground=TEXT, arrowcolor=TEXT, padding=4)
style.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", TEXT)],
          selectbackground=[("readonly", FIELD)], selectforeground=[("readonly", TEXT)])
style.configure("TSpinbox", fieldbackground=FIELD, foreground=TEXT, arrowcolor=TEXT, padding=4)
mainWindow.option_add("*TCombobox*Listbox.background", FIELD)
mainWindow.option_add("*TCombobox*Listbox.foreground", TEXT)
mainWindow.option_add("*TCombobox*Listbox.selectBackground", ACCENT)
mainWindow.option_add("*TCombobox*Listbox.selectForeground", "white")

# Header with the title , mode selector, and add button
header = tk.Frame(mainWindow, bg=ACCENT)
header.pack(fill="x")
titleLabel = tk.Label(header, text="Review Hub", font=(FONT, 18, "bold"), bg=ACCENT, fg="white", cursor="hand2")
titleLabel.pack(side="left", padx=22, pady=14)
titleLabel.bind("<Button-1>", lambda e: openMode("Home"))
addButton = ttk.Button(header, text="+ Add review", command=addUpdateListbox)

# the two pages: home and the browse page (search bar + names + details)
homeFrame = tk.Frame(mainWindow, bg=BG)
browseFrame = tk.Frame(mainWindow, bg=BG)
searchFrame = tk.Frame(browseFrame, bg=BG)

# mode selector 
modeDropdown = ttk.Combobox(header, values=["Home", "Restaurants", "Movies", "TV-shows"], state="readonly")
modeDropdown.set("Home")

# Important to remember must use: "<<ComboboxSelected>>" string exactly to get event to work.
modeDropdown.bind("<<ComboboxSelected>>", display)
restaurantfilterDropdown = ttk.Combobox(searchFrame, values=["Name", "Oldest First", "Newest First", "Range", "Address", "Cuisine"], state="readonly")
restaurantfilterDropdown.set("Name")
moviefilterDropdown = ttk.Combobox(searchFrame, values=["Name", "Oldest First", "Newest First", "Range", "Genre", "Movie Length"], state="readonly")
moviefilterDropdown.set("Name")
TvShowfilterDropdown = ttk.Combobox(searchFrame, values=["Name", "Oldest First", "Newest First", "Range", "Genre", "Number of Episodes"], state="readonly")
TvShowfilterDropdown.set("Name")
modeDropdown.pack(side="right", padx=22)
restaurantfilterDropdown.pack_forget()
moviefilterDropdown.pack_forget()
TvShowfilterDropdown.pack_forget()
# Search bar
searchInput = ttk.Entry(searchFrame)
button = ttk.Button(searchFrame, text="Search", command=applySearch)
undoButton = ttk.Button(searchFrame, text="Undo Search/Filter", command=undoSearch)
searchInput.bind("<Return>", applySearch)
for dropdown in (restaurantfilterDropdown, moviefilterDropdown, TvShowfilterDropdown):
    dropdown.bind("<<ComboboxSelected>>", applySearch)
# fill changes with window size, this is in the horizontal direction.
searchFrame.pack(fill="x", pady=(16, 12))
searchInput.pack(side="left", fill="x", expand=True)
button.pack(side="left", padx=8)
undoButton.pack(side="left")
# one line under the search bar for the number of results, hints and input errors
resultLabel = tk.Label(browseFrame, text="", bg=BG, fg=MUTED, anchor="w", font=(FONT, 10))
resultLabel.pack(fill="x", pady=(0, 6))

# names on the left (listArea), details on the right (detailPane)
bodyFrame = tk.Frame(browseFrame, bg=BG)
bodyFrame.pack(fill="both", expand=True)
bodyFrame.columnconfigure(1, weight=1)
bodyFrame.rowconfigure(0, weight=1)
listArea = tk.Frame(bodyFrame, bg=BG)
listArea.grid(row=0, column=0, sticky="ns", padx=(0, 16))
detailPane = tk.Frame(bodyFrame, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
detailPane.grid(row=0, column=1, sticky="nsew")

restaurantNamesFrame = tk.Frame(listArea, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
restaurantScrollbar = tk.Scrollbar(restaurantNamesFrame)
restaurantScrollbar.pack(side="right", fill="y")
# connecting scrollbar to the listbox.
restaurantListbox = tk.Listbox(restaurantNamesFrame, yscrollcommand=restaurantScrollbar.set, **LISTBOX_STYLE)
# This changes or scrolls the items we can see in the y direction of the listbox when we drag the scrollbar.
restaurantScrollbar.config(command=restaurantListbox.yview)
restaurantListbox.pack(side="left", fill="both", expand=True)

movieNamesFrame = tk.Frame(listArea, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
movieScrollbar = tk.Scrollbar(movieNamesFrame)
movieScrollbar.pack(side="right", fill="y")
# connecting scrollbar to the listbox.
movieListbox = tk.Listbox(movieNamesFrame, yscrollcommand=movieScrollbar.set, **LISTBOX_STYLE)
# This changes or scrolls the items we can see in the y direction of the listbox when we drag the scrollbar.
movieScrollbar.config(command=movieListbox.yview)
movieListbox.pack(side="left", fill="both", expand=True)

tvshowNamesFrame = tk.Frame(listArea, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
tvshowScrollbar = tk.Scrollbar(tvshowNamesFrame)
tvshowScrollbar.pack(side="right", fill="y")
# connecting scrollbar to the listbox.
tvshowListbox = tk.Listbox(tvshowNamesFrame, yscrollcommand=tvshowScrollbar.set, **LISTBOX_STYLE)
# This changes or scrolls the items we can see in the y direction of the listbox when we drag the scrollbar.
tvshowScrollbar.config(command=tvshowListbox.yview)
tvshowListbox.pack(side="left", fill="both", expand=True)

# Home page
tk.Label(homeFrame, text="Welcome to Review Hub", font=(FONT, 26, "bold"), bg=BG, fg=TEXT).pack(anchor="w")
tk.Label(homeFrame, text="Pick a category to read, add or edit your reviews.", font=(FONT, 12), bg=BG,
         fg=MUTED).pack(anchor="w", pady=(2, 20))
cardsRow = tk.Frame(homeFrame, bg=BG)
cardsRow.pack(fill="x")
for column, (title, blurb) in enumerate([("Restaurants", "Places you've eaten"), ("Movies", "Films you've watched"),
                                         ("TV-shows", "Series you've followed")]):
    card = tk.Frame(cardsRow, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
    card.grid(row=0, column=column, sticky="nsew", padx=8)
    cardsRow.columnconfigure(column, weight=1, uniform="cards")
    tk.Frame(card, bg=ACCENT, height=6).pack(fill="x")
    tk.Label(card, text=title, font=(FONT, 18, "bold"), bg=CARD, fg=TEXT).pack(anchor="w", padx=18, pady=(14, 0))
    tk.Label(card, text=blurb, font=(FONT, 11), bg=CARD, fg=MUTED).pack(anchor="w", padx=18)
    ttk.Button(card, text="Browse", style="Accent.TButton", command=lambda t=title: openMode(t)).pack(
        anchor="w", padx=18, pady=(14, 18))
homeFrame.pack(fill="both", expand=True, padx=28, pady=22)


mainWindow.mainloop()