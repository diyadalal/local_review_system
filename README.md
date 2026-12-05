# Review System

A desktop app for keeping your own reviews of restaurants, movies and TV shows. Browse them in a list, read the details, and add, edit, delete, search, filter and sort your reviews. Reviews are stored in a local SQLite database.

Built with Python, Tkinter (the interface), SQLite (the database) and Pillow (pictures).

## Requirements

- Python 3.8 or newer
- Tkinter and sqlite3
- Pillow

```
pip install pillow
```

## Running the app

cd to the project folder, then run:

```
python MainPage.py
```

## Using the app

**Home page.** Click a category card (or pick one in the dropdown at the top right) to open it. Click the "Review Hub" title to return home.

**Browsing.** Pick a name in the list on the left to see its details on the right: picture, rating, review and the category's extra fields.

**Adding a review.** Click **+ Add review** while in a category. Fill in the form and press **Submit review**.

**Editing and deleting.** Use the **edit review** and **delete review** buttons in the details panel. Deleting asks for confirmation and cannot be undone.

**Pictures.** The picture you choose is copied into the `images/` folder, so the original can be moved or deleted afterwards. If the same picture is already stored it is reused instead of copied again.

## Searching, filtering and sorting

Type in the search box and press **Search** (or Enter). The dropdown next to it decides what the text is matched against.

## The database and seed data

On first run the app creates `reviewDatabase.db` from `schema.sql`, then adds the starter reviews from `seed.sql`.

- Seeding runs only once. Changing `seed.sql` later has no effect on an existing database.
- To start over, close the app and delete `reviewDatabase.db`. The next run rebuilds it, and any reviews you added yourself are lost. The pictures in `images/` are kept.
- To add new seed rows without losing your data, raise the version number in `Logic.setup()` (change `if version < 1:` and `version = 1` to `2`, and so on). Only rows whose name isn't already in the table are added, and existing rows are never updated.
- If a column is added or changed in `schema.sql`, an existing database is not updated. Delete it to apply the new schema.
