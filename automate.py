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
# MONITORS
# ------------------------------------------------------------

monitors = get_monitors()

root = tk.Tk()
root.withdraw()


# ------------------------------------------------------------
# LOAD + CACHE BATCHES
# ------------------------------------------------------------

batch_folders = sorted(
    ROOT.glob("batch_*"),
    key=lambda p: int(p.name.split("_")[1])
)

batches = []

print("Loading photos...")

for folder in batch_folders:

    print(f"Loading {folder.name}...")

    photos = sorted(
        [
            p
            for p in folder.iterdir()
            if p.is_file()
            and p.suffix.lower() in EXTENSIONS
        ]
    )

    batch_images = []

    for photo_path in photos:

        # One cached image for each monitor.
        monitor_images = []

        image = Image.open(
            photo_path
        ).convert("RGB")

        for monitor in monitors:

            # Make a copy because each monitor
            # can have a different resolution.
            resized = image.copy()

            # Fit entire photo inside monitor.
            resized.thumbnail(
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
            x = (
                monitor.width
                - resized.width
            ) // 2

            y = (
                monitor.height
                - resized.height
            ) // 2

            canvas.paste(
                resized,
                (x, y),
            )

            # Convert to Tkinter image.
            tk_image = ImageTk.PhotoImage(
                canvas
            )

            monitor_images.append(
                tk_image
            )

        batch_images.append(
            monitor_images
        )

    batches.append(
        batch_images
    )

print("Finished loading photos.")


# ------------------------------------------------------------
# WINDOWS
# ------------------------------------------------------------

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

# Which batch is currently on each monitor.
#
# [0, 1, 2, 3]
#
# Monitor 1 -> batch_1
# Monitor 2 -> batch_2
# Monitor 3 -> batch_3
# Monitor 4 -> batch_4

monitor_batches = list(
    range(len(monitors))
)

# Current photo.
photo_index = 0


# ------------------------------------------------------------
# SHOW PHOTOS
# ------------------------------------------------------------

def show_photos():

    for monitor_index in range(
        len(monitors)
    ):

        batch_index = monitor_batches[
            monitor_index
        ]

        image = batches[
            batch_index
        ][
            photo_index
        ][
            monitor_index
        ]

        labels[
            monitor_index
        ].configure(
            image=image
        )

        # Keep reference.
        labels[
            monitor_index
        ].image = image


# ------------------------------------------------------------
# ROTATE BATCHES RIGHT
# ------------------------------------------------------------

def rotate_batches():

    global monitor_batches

    # [0, 1, 2, 3]
    #
    # becomes
    #
    # [3, 0, 1, 2]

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

    # End of batch.
    if photo_index >= len(
        batches[0]
    ):

        photo_index = 0

        rotate_batches()

    show_photos()


# ------------------------------------------------------------
# CLICK
# ------------------------------------------------------------

# IMPORTANT:
# Bind only to the label.
#
# Do not bind both the window and label.

for label in labels:

    label.bind(
        "<Button-1>",
        next_photo,
    )


# ------------------------------------------------------------
# ESC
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