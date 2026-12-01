"""Pop-up form for adding, editing and deleting reviews."""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import Logic

# Extra fields shown for each category
EXTRA_FIELDS = {
    "Restaurant": ["Address", "Cuisine"],
    "Movie": ["Genre", "Length"],
    "TV show": ["Genre", "Number of episodes"],
}
#hint at input format
LABEL_HINTS = {"Length": "Length (e.g. 2h10m)"}


def open_review_form(win, category, on_submit=None, initial=None):
    editing = initial is not None
    initial = initial or {}
    action = "Edit" if editing else "Add"


    win.title(f"{action} {category} review")
    win.minsize(440, 520)   # grows automatically if the content needs more room
    win.configure(bg=ttk.Style().lookup("TFrame", "background") or win.cget("bg"))   # match the main window

    body = ttk.Frame(win, padding=15)
    body.pack(fill="both", expand=True)
    body.columnconfigure(1, weight=1)

    ttk.Label(body, text=f"{action} a {category} review",
              font=("Helvetica", 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
    fields = {}   # label -> ttk.Entry
    row = 1

    def add_entry(label, value=""):
        nonlocal row
        ttk.Label(body, text=LABEL_HINTS.get(label, label)).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 10))
        entry = ttk.Entry(body)
        entry.insert(0, value)
        entry.grid(row=row, column=1, sticky="ew", pady=4)
        fields[label] = entry
        row += 1

    add_entry("Name", initial.get("name", ""))

    # Rating 0-10
    ttk.Label(body, text="Rating (0-10)").grid(row=row, column=0, sticky="w", pady=4)
    ratingVar = tk.StringVar(value=str(initial.get("rating", 8)))
    ttk.Spinbox(body, from_=0, to=10, width=5, textvariable=ratingVar).grid(
        row=row, column=1, sticky="w", pady=4)
    row += 1

    # Category-specific fields
    for label in EXTRA_FIELDS.get(category, []):
        add_entry(label, initial.get(label, ""))

    # Review text
    ttk.Label(body, text="Review").grid(row=row, column=0, sticky="nw", pady=4)
    reviewText = tk.Text(body, height=6, wrap="word", bg="#3d4049", fg="#e8eef9", insertbackground="#e8eef9")
    reviewText.insert("1.0", initial.get("review", ""))
    reviewText.grid(row=row, column=1, sticky="ew", pady=4)
    row += 1

    # Optional image
    imagePath = {"value": initial.get("image")}

    def choose_image():
        path = filedialog.askopenfilename(
            parent=win, title="Choose an image",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.gif"), ("All files", "*.*")])
        if path:
            imagePath["value"] = path
            imageLabel.config(text=os.path.basename(path))

    def remove_image():
        imagePath["value"] = None
        imageLabel.config(text="No image chosen")

    ttk.Label(body, text="Image").grid(row=row, column=0, sticky="w", pady=4)
    imgFrame = ttk.Frame(body)
    imgFrame.grid(row=row, column=1, sticky="ew", pady=4)
    imageLabel = ttk.Label(imgFrame, text=os.path.basename(imagePath["value"]) if imagePath["value"] else "No image chosen")
    ttk.Button(imgFrame, text="Choose...", command=choose_image).pack(side="left")
    ttk.Button(imgFrame, text="Remove", command=remove_image).pack(side="left", padx=(6, 0))
    imageLabel.pack(side="left", padx=8)
    row += 1

    def submit():
        name = fields["Name"].get().strip()
        if not name:
            messagebox.showwarning("Missing name", "Please enter a name.", parent=win)
            return
        try:
            rating = int(ratingVar.get())
            if not 0 <= rating <= 10:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Invalid rating",
                                   "Rating must be a whole number from 0 to 10.", parent=win)
            return
        review = reviewText.get("1.0", "end").strip()
        if not review:
            messagebox.showwarning("Missing review", "Please write a review.", parent=win)
            return

        data = {"category": category, "name": name, "rating": rating,
                "review": review, "image": imagePath["value"]}
        for label in EXTRA_FIELDS.get(category, []):
            data[label] = fields[label].get().strip()
            if not data[label]:     # these are NOT NULL in the database but "" was accepted
                messagebox.showwarning("Missing " + label.lower(), "Please enter the " + label.lower() + ".", parent=win)
                return
        if "Number of episodes" in data:
            try:
                if int(data["Number of episodes"]) < 0:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Invalid episodes",
                                       "Number of episodes must be a whole number.", parent=win)
                return

        if "Length" in data:
            minutes = Logic.parseLength(data["Length"])
            if minutes is None:
                messagebox.showwarning("Invalid length",
                                       "Enter the length in minutes (e.g. 130) or as hours and minutes (e.g. 2h10m).",
                                       parent=win)
                return
            data["Length"] = minutes     # stored as whole minutes so it can be sorted and filtered

        # Save to the database
        if editing:
            ok = Logic.updateReview(category, initial["id"], data)
        else:
            ok = Logic.addReview(category, data)
        if not ok:
            messagebox.showerror("Could not save", "Saving the review failed. Check the console for details.", parent=win)
            return

        win.destroy()
        if on_submit:
            on_submit(data)

    # Pinned to the bottom of the window
    buttons = ttk.Frame(win, padding=(15, 10))
    buttons.pack(side="bottom", fill="x", before=body)
    ttk.Button(buttons, text="Save changes" if editing else "Submit review", style="Accent.TButton", command=submit).pack(side="right")
    ttk.Button(buttons, text="Cancel", command=win.destroy).pack(side="right", padx=6)

    fields["Name"].focus()
    win.bind("<Escape>", lambda e: win.destroy())
    try:
        win.wait_visibility()   # grab_set raises TclError if the window is not on screen yet
        win.grab_set()          # block the main window until closed
    except tk.TclError:
        pass

def delete_review(parent, category, review_id, name="", on_deleted=None):
    label = f'"{name}"' if name else "this review"
    if not messagebox.askyesno("Delete review", f"Delete {label}? This can't be undone.", parent=parent):
        return
    if not Logic.deleteReview(category, review_id):
        messagebox.showerror("Could not delete", "Deleting the review failed.", parent=parent)
        return
    if on_deleted:
        on_deleted()