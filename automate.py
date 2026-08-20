import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk
from screeninfo import get_monitors


# ------------------------------------------------------------
# SETTINGS
# ------------------------------------------------------------

ROOT = Path(__file__).parent

EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
}


# ------------------------------------------------------------
# LOAD BATCHES
# ------------------------------------------------------------

batch_folders = sorted(
    ROOT.glob("batch_*"),
    key=lambda p: int(p.name.split("_")[1])
)

batches = []

for folder in batch_folders:
    photos = sorted(
        [
            p
            for p in folder.iterdir()
            if p.is_file()
            and p.suffix.lower() in EXTENSIONS
        ]
    )

    batches.append(photos)


# ------------------------------------------------------------
# MONITORS
# ------------------------------------------------------------

monitors = get_monitors()

root = tk.Tk()
root.withdraw()

windows = []
labels = []

for monitor in monitors:

    window = tk.Toplevel(root)

    window.overrideredirect(True)

    window.geometry(
        f"{monitor.width}x{monitor.height}"
        f"+{monitor.x}+{monitor.y}"
    )

    window.configure(
        bg="black",
        cursor="none",
    )

    label = tk.Label(
        window,
        bg="black",
    )

    label.pack(
        fill="both",
        expand=True,
    )

    windows.append(window)
    labels.append(label)


# ------------------------------------------------------------
# STATE
# ------------------------------------------------------------

# Batch assigned to each monitor.
#
# Initially:
#
# monitor 1 -> batch_1
# monitor 2 -> batch_2
# monitor 3 -> batch_3
# monitor 4 -> batch_4

monitor_batches = list(range(len(monitors)))

# Current photo number.
photo_index = 0

# Cache resized images.
image_cache = {}


# ------------------------------------------------------------
# GET IMAGE
# ------------------------------------------------------------

def get_image(batch_index, photo_index, monitor_index):

    key = (
        batch_index,
        photo_index,
        monitor_index,
    )

    if key in image_cache:
        return image_cache[key]

    monitor = monitors[monitor_index]

    path = batches[batch_index][photo_index]

    image = Image.open(path).convert("RGB")

    # Fit entire photo inside monitor.
    image.thumbnail(
        (
            monitor.width,
            monitor.height,
        ),
        Image.Resampling.LANCZOS,
    )

    # Black background.
    canvas = Image.new(
        "RGB",
        (
            monitor.width,
            monitor.height,
        ),
        "black",
    )

    # Center image.
    x = (monitor.width - image.width) // 2
    y = (monitor.height - image.height) // 2

    canvas.paste(
        image,
        (x, y),
    )

    photo = ImageTk.PhotoImage(canvas)

    image_cache[key] = photo

    return photo


# ------------------------------------------------------------
# SHOW ALL MONITORS
# ------------------------------------------------------------

def show_photos():

    for monitor_index in range(len(monitors)):

        batch_index = monitor_batches[monitor_index]

        photo = get_image(
            batch_index,
            photo_index,
            monitor_index,
        )

        labels[monitor_index].configure(
            image=photo
        )

        labels[monitor_index].image = photo


# ------------------------------------------------------------
# ROTATE BATCHES RIGHT
# ------------------------------------------------------------

def rotate_batches():

    global monitor_batches

    # Example:
    #
    # Before:
    #
    # [batch_1, batch_2, batch_3, batch_4]
    #
    # After:
    #
    # [batch_4, batch_1, batch_2, batch_3]

    monitor_batches = (
        monitor_batches[-1:]
        + monitor_batches[:-1]
    )


# ------------------------------------------------------------
# NEXT PHOTO
# ------------------------------------------------------------

def next_photo(event=None):

    global photo_index

    # Advance one photo.
    photo_index += 1

    # --------------------------------------------------------
    # Reached the end of the batch.
    # --------------------------------------------------------

    if photo_index >= len(batches[0]):

        # Start at first photo again.
        photo_index = 0

        # Rotate batches right.
        rotate_batches()

    # Update ALL monitors.
    show_photos()


# ------------------------------------------------------------
# CLICK
# ------------------------------------------------------------

# IMPORTANT:
# Bind ONLY to the label.
#
# Do NOT also bind the window, otherwise a click can
# trigger the function twice.

for label in labels:
    label.bind(
        "<Button-1>",
        next_photo,
    )


# ------------------------------------------------------------
# ESC TO EXIT
# ------------------------------------------------------------

root.bind_all(
    "<Escape>",
    lambda event: root.destroy(),
)


# ------------------------------------------------------------
# START
# ------------------------------------------------------------

show_photos()

root.mainloop()