import tkinter as tk
from pathlib import Path
import logging

from PIL import Image, ImageTk
from screeninfo import get_monitors


# ============================================================
# SETTINGS
# ============================================================

ROOT = Path(__file__).parent

EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
}

LOG_FILE = ROOT / "photo_wall.log"


# ============================================================
# LOGGING
# ============================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

log = logging.getLogger(__name__)


# ============================================================
# START
# ============================================================

log.info("Starting photo wall")

root = tk.Tk()
root.withdraw()


# ============================================================
# MONITORS
# ============================================================

monitors = get_monitors()

log.info(
    "Detected %d monitor(s)",
    len(monitors),
)

for index, monitor in enumerate(monitors):

    log.info(
        "Monitor %d: %dx%d at (%d, %d)",
        index + 1,
        monitor.width,
        monitor.height,
        monitor.x,
        monitor.y,
    )

''' filter out laptop display if neccesary
all_monitors = get_monitors()

monitors = [
    monitor
    for index, monitor in enumerate(all_monitors)
    if index not in IGNORE_MONITORS
]

monitors = monitors[:len(batch_folders)]
'''


# ============================================================
# LOAD + CACHE BATCHES
# ============================================================

batch_folders = sorted(
    ROOT.glob("batch_*"),
    key=lambda p: int(
        p.name.split("_")[1]
    ),
)

batches = []

log.info(
    "Found %d batch folder(s)",
    len(batch_folders),
)


for batch_number, folder in enumerate(
    batch_folders,
    start=1,
):

    log.info(
        "Loading %s",
        folder.name,
    )

    photos = sorted(
        [
            p
            for p in folder.iterdir()
            if p.is_file()
            and p.suffix.lower() in EXTENSIONS
        ]
    )

    log.info(
        "%s contains %d photo(s)",
        folder.name,
        len(photos),
    )

    batch_images = []

    for photo_number, photo_path in enumerate(
        photos,
        start=1,
    ):

        log.info(
            "Loading %s: %d/%d",
            photo_path.name,
            photo_number,
            len(photos),
        )

        monitor_images = []

        image = Image.open(
            photo_path
        ).convert("RGB")

        for monitor in monitors:

            resized = image.copy()

            # ------------------------------------------------
            # Fit entire photo inside monitor.
            # ------------------------------------------------

            resized.thumbnail(
                (
                    monitor.width,
                    monitor.height,
                ),
                Image.Resampling.LANCZOS,
            )

            # ------------------------------------------------
            # Black background.
            # ------------------------------------------------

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

            # ------------------------------------------------
            # Convert to Tkinter image.
            # ------------------------------------------------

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

    log.info(
        "Finished loading %s",
        folder.name,
    )


log.info(
    "Finished loading all batches"
)


# ============================================================
# WINDOWS
# ============================================================

windows = []
labels = []

for monitor_index, monitor in enumerate(
    monitors
):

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


log.info(
    "Created %d monitor window(s)",
    len(windows),
)


# ============================================================
# STATE
# ============================================================

# Batch assigned to each monitor.
#
# Example:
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

photo_index = 0


# ============================================================
# LOG CURRENT ASSIGNMENTS
# ============================================================

def log_assignments():

    assignments = []

    for monitor_index, batch_index in enumerate(
        monitor_batches
    ):

        batch_name = batch_folders[
            batch_index
        ].name

        assignments.append(
            f"M{monitor_index + 1}={batch_name}"
        )

    log.info(
        "Assignments: %s",
        " | ".join(assignments),
    )


# ============================================================
# SHOW PHOTOS
# ============================================================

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

        # Keep reference alive.
        labels[
            monitor_index
        ].image = image


# ============================================================
# ROTATE BATCHES RIGHT
# ============================================================

def rotate_batches():

    global monitor_batches

    old_assignments = monitor_batches.copy()

    # --------------------------------------------------------
    # Shift everything right.
    #
    # [0, 1, 2, 3]
    #
    # becomes
    #
    # [3, 0, 1, 2]
    # --------------------------------------------------------

    monitor_batches = (
        monitor_batches[-1:]
        + monitor_batches[:-1]
    )

    log.info(
        "Batch rotation: %s -> %s",
        old_assignments,
        monitor_batches,
    )

    log_assignments()


# ============================================================
# NEXT PHOTO
# ============================================================

def next_photo(event=None):

    global photo_index

    log.info(
        "Click received"
    )

    # --------------------------------------------------------
    # Advance one photo.
    # --------------------------------------------------------

    photo_index += 1

    # --------------------------------------------------------
    # End of batch.
    # --------------------------------------------------------

    if photo_index >= len(
        batches[0]
    ):

        log.info(
            "End of batch reached"
        )

        photo_index = 0

        rotate_batches()

    log.info(
        "Displaying photo %d/%d",
        photo_index + 1,
        len(batches[0]),
    )

    show_photos()


# ============================================================
# CLICK
# ============================================================

# Only bind to the labels.
#
# Do NOT bind to both the window and label.

for label in labels:

    label.bind(
        "<Button-1>",
        next_photo,
    )


# ============================================================
# ESC
# ============================================================

def shutdown(event=None):

    log.info(
        "Shutting down"
    )

    root.destroy()


root.bind_all(
    "<Escape>",
    shutdown,
)


# ============================================================
# INITIAL DISPLAY
# ============================================================

log.info(
    "Initial batch assignments:"
)

log_assignments()

log.info(
    "Displaying photo 1/%d",
    len(batches[0]),
)

show_photos()


# ============================================================
# RUN
# ============================================================

log.info(
    "Photo wall ready"
)

root.mainloop()

log.info(
    "Photo wall stopped"
)