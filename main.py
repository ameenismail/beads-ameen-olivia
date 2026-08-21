import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from tkinter import filedialog
from tkinter.colorchooser import askcolor
import numpy as np
##import sys
##modifier = "Command" if sys.platform == "darwin" else "Control"

# parameters
cell_size_curr = 10
scale_factor = 1.
offset_x_curr = 0 
offset_y_curr = 0

# palette
palette = ["white", "black", "beige", "brown", "red", "blue", "lime", "yellow", "purple", "cyan"]
palette_swatches = []
colour_curr = 0 

root = tk.Tk()
root.title("BAO v1.2")

h = ttk.Scrollbar(root, orient=tk.HORIZONTAL)
v = ttk.Scrollbar(root, orient=tk.VERTICAL)
canvas = tk.Canvas(root, bg="white", scrollregion=(-200, -200, 200, 200), yscrollcommand=v.set, xscrollcommand=h.set)
h['command'] = canvas.xview
v['command'] = canvas.yview

workspace = canvas.create_rectangle(-200, -200, 200, 200, fill="", outline="")
canvas.configure(scrollregion=canvas.bbox("all"))

palette_canvas = tk.Canvas(root, width=60, bg="gray")
palette_canvas.grid(row=0, column=0, sticky="ns")

canvas.grid(row=0, column=1, sticky="nsew")
v.grid(row=0, column=2, sticky="ns")
h.grid(row=1, column=1, sticky="ew")

root.rowconfigure(0, weight=1)
root.columnconfigure(1, weight=1)



def choose_colour(colour):
    global colour_curr
    swatch_old = palette_swatches[colour_curr]
    palette_canvas.itemconfig(swatch_old, outline="gray", width=1)
    swatch_new = palette_swatches[colour]
    palette_canvas.itemconfig(swatch_new, outline="white", width=3)
    colour_curr = colour


y = 10
for idx, colour in enumerate(palette):
    rectangle = palette_canvas.create_rectangle(
        10, y,
        50, y + 40,
        fill=colour,
        outline="gray",
        width=1
    )

    palette_swatches.append(rectangle)
    ##swatches.append((rectangle, colour))

    # Bind a click to this particular rectangle
    palette_canvas.tag_bind(
        rectangle,
        "<Button-1>",
        lambda event, c=idx: choose_colour(c)
    )

    y += 50

def change_colour():
    colour_info = askcolor(initialcolor=palette[colour_curr], title="Replace current colour")
    rgb, new_colour_str = colour_info
    if not new_colour_str:
        return
    palette[colour_curr] = new_colour_str
    # change the appearance of the swatch
    swatch = palette_swatches[colour_curr]
    palette_canvas.itemconfig(swatch, fill=new_colour_str)
    recolour_grid()




def initialize_grid(rows=100, cols=16, bg_colour=0):
    """Returns a new, blank grid of the requested size and background colour."""
    x_dim = max(200, 2 * cols * cell_size_curr)
    y_dim = int(max(200, 1.1 * rows * cell_size_curr))
    canvas.coords(workspace, -x_dim, -y_dim, x_dim, y_dim)
    canvas.config(scrollregion=canvas.bbox("all"))
    return np.full((rows, cols), bg_colour, dtype=int)

def resize_canvas():
    rows, cols = grid.shape
    x_dim = max(200, 2 * cols * cell_size_curr)
    y_dim = int(max(200, 1.1 * rows * cell_size_curr))
    canvas.coords(workspace, -x_dim, -y_dim, x_dim, y_dim)
    canvas.config(scrollregion=canvas.bbox("all"))


grid = initialize_grid()


def redraw_grid():
    """Recreate the Canvas rectangles to match the current grid. This will mess up the view; it probably shouldn't be used outside of reset_view."""

    global rectangles

    # Delete all existing rectangles
    canvas.delete("cell")

    rows, cols = grid.shape

    # Create a new rectangle-ID array
    rectangles = np.empty((rows, cols), dtype=object)
    rectangles.fill(None)

    width = canvas.winfo_width()
    height = canvas.winfo_height()

    if width <= 0 or height <= 0:
        return

    cell_size = cell_size_curr

    for row in range(rows):
        for col in range(cols):

            x1 = col * cell_size
            y1 = row * cell_size
            x2 = x1 + cell_size
            y2 = y1 + cell_size

            color = palette[ grid[row, col] ]

            rectangles[row, col] = canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=color,
                outline="gray",
                tags="cell"
            )


def recolour_grid():
    """Recolours grid without destroying existing rectangles."""
    rows, cols = rectangles.shape
    for row in range(rows):
        for col in range(cols):
            canvas.itemconfig(rectangles[row, col], fill=palette[grid[row, col]])


def reset_view():
    """Calculate cell size and grid position."""
    global cell_size_curr, offset_x_curr, offset_y_curr, scale_factor

    canvas.scale("all", 0, 0, 1/scale_factor , 1/scale_factor)
    resize_canvas()

    offset_x_curr = offset_x_curr / scale_factor
    offset_y_curr = offset_y_curr / scale_factor
    scale_factor = 1

    width, height = canvas.winfo_width(), canvas.winfo_height()

    canvas.xview_moveto(0.5)
    canvas.yview_moveto(0.5)
    offset_x_curr = 0.
    offset_y_curr = 0.
    
    redraw_grid()


def zoom_grid(amount):
    """Resize the cells."""
    cx, cy = canvas.canvasx(canvas.winfo_width() / 2), canvas.canvasy(canvas.winfo_height() / 2)
    canvas.scale("all", cx, cy, amount, amount)
    canvas.configure(scrollregion=canvas.bbox("all"))
    global scale_factor, offset_x_curr, offset_y_curr
    scale_factor *= amount
    offset_x_curr = cx + (offset_x_curr - cx) * amount
    offset_y_curr = cy + (offset_y_curr - cy) * amount



def get_cell(event):
    """Return the (row, col) corresponding to a mouse position."""

    width = canvas.winfo_width()
    height = canvas.winfo_height()

    cell_size, offset_x, offset_y = cell_size_curr, offset_x_curr, offset_y_curr

    col = int((canvas.canvasx(event.x) - offset_x) // (scale_factor * cell_size) )
    row = int((canvas.canvasy(event.y) - offset_y) // (scale_factor * cell_size) )

    rows, cols = grid.shape

    if 0 <= row < rows and 0 <= col < cols:
        return row, col

    return None

panning = False
# Start dragging
def start_pan(event):
    global panning
    panning = True
    canvas.scan_mark(event.x, event.y)

# Move the canvas while dragging
def on_drag(event):
    if panning:
        canvas.scan_dragto(event.x, event.y, gain=1)

    cell = get_cell(event)
    
    if cell is None:
        return

    row, col = cell

    grid[row, col] = colour_curr

    canvas.itemconfig(
        rectangles[row, col],
        fill=palette[colour_curr]
    )

def on_click(event):
    """Toggle the clicked cell."""

    cell = get_cell(event)

    if cell is None: # we clicked outside the cells, so start panning!
        start_pan(event)
        return

    global panning
    panning = False

    row, col = cell

    # Toggle between 0 and 1
    grid[row, col] = colour_curr 

    canvas.itemconfig(
        rectangles[row, col],
        fill=palette[colour_curr]
    )


def add_row(top=False):
    """Add a new white row to the bottom of the grid."""

    global grid

    new_row = np.full((1, grid.shape[1]), 'white', dtype=grid.dtype)

    if top:
        grid = np.vstack((new_row, grid))
    else:
        grid = np.vstack((grid, new_row))

    redraw_grid()
    resize_canvas()


def add_column(left=False):
    """Add a new white column to the right of the grid."""

    global grid

    new_column = np.full((grid.shape[0], 1), 'white', dtype=grid.dtype)

    if left:
        grid = np.hstack((new_column, grid))
    else:
        grid = np.hstack((grid, new_column))

    redraw_grid()
    resize_canvas()

def delete_row(top=False):
    """Delete the bottom row of the grid."""

    global grid

    # Don't allow the grid to become empty
    if grid.shape[0] <= 1:
        return

    if top:
        grid = np.delete(grid, 0, axis=0)
    else:
        grid = np.delete(grid, -1, axis=0)

    redraw_grid()
    resize_canvas()

def delete_column(left=False):
    """Delete the rightmost column of the grid."""

    global grid

    # Don't allow the grid to become empty
    if grid.shape[1] <= 1:
        return

    if left:
        grid = np.delete(grid, 0, axis=1)
    else:
        grid = np.delete(grid, -1, axis=1)

    redraw_grid()
    resize_canvas()

def ask_grid_size(parent):
    dialog = tk.Toplevel(parent)
    dialog.title("Grid Size")
    dialog.resizable(False, False)
    dialog.grab_set()

    tk.Label(dialog, text="Grid width:").grid(row=0, column=0, padx=10, pady=10)
    width_entry = tk.Entry(dialog)
    width_entry.grid(row=0, column=1, padx=10, pady=10)

    tk.Label(dialog, text="Grid height:").grid(row=1, column=0, padx=10, pady=10)
    height_entry = tk.Entry(dialog)
    height_entry.grid(row=1, column=1, padx=10, pady=10)

    def submit():
        try:
            width = int(width_entry.get())
            height = int(height_entry.get())

            if width < 1 or height < 1:
                raise ValueError

            global grid
            grid = initialize_grid(height, width)
            redraw_grid()
            reset_view()
            dialog.destroy()

        except ValueError:
            messagebox.showerror(
                "Invalid Size",
                "Width and height must be positive integers.",
                parent=dialog
            )

    def cancel():
        dialog.destroy()

    tk.Button(dialog, text="OK", command=submit).grid(
        row=2, column=0, padx=10, pady=10
    )

    tk.Button(dialog, text="Cancel", command=cancel).grid(
        row=2, column=1, padx=10, pady=10
    )

    ##dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
    parent.wait_window(dialog)

def fill_grid():
    global grid
    grid = np.full(grid.shape, colour_curr, dtype=int)
    recolour_grid()

def load_grid_from_file():
    global grid

    filename = filedialog.askopenfilename(
        title="Load Pixel Grid",
        filetypes=[
            ("Beads Ameen-Olivia", "*.bao"),
            ("All files", "*.*")
        ]
    )

    if not filename:
        return  # User cancelled

    try:
        with open(filename, 'rb') as f:
            grid = np.load(filename)
        redraw_grid()
        resize_canvas()
        reset_view()

    except (OSError, ValueError, TypeError) as e:
        messagebox.showerror(
            "Load Error",
            f"Could not load the selected file:\n\n{e}"
        )
    
def save_grid_to_file():
    filename = filedialog.asksaveasfilename(
        title="Save Grid",
        defaultextension=".bao",
        filetypes=[
            ("Beads Ameen-Olivia", "*.bao"),
            ("All files", "*.*")
        ]
    )

    if not filename:
        return  # User cancelled

    with open(filename, 'wb') as f:
        np.save(f, grid)

# --------------------
# Menu
# --------------------

menu_bar = tk.Menu(root)

grid_menu = tk.Menu(menu_bar, tearoff=False)

grid_menu.add_command(
    label="Blank Grid",
    command=lambda: ask_grid_size(root)
)

grid_menu.add_command(
    label="Fill with selected colour",
    command=fill_grid
)

grid_menu.add_command(
    label="Load Grid",
    command=load_grid_from_file
)

grid_menu.add_command(
    label="Save Grid",
    command=save_grid_to_file
)

menu_bar.add_cascade(
    label="Grid",
    menu=grid_menu
)

edit_menu = tk.Menu(menu_bar, tearoff=False)

edit_menu.add_command(
    label="Change selected colour",
    command=change_colour
)

add_menu = tk.Menu(edit_menu, tearoff=False)

add_menu.add_command(
    label="Bottom Row",
    command=add_row
)

add_menu.add_command(
    label="Top Row",
    command=lambda: add_row(True)
)

add_menu.add_command(
    label="Right Column",
    command=add_column
)

add_menu.add_command(
    label="Left Column",
    command=lambda: add_column(True)
)

edit_menu.add_cascade(label="Add", menu=add_menu)

del_menu = tk.Menu(edit_menu, tearoff=False)

del_menu.add_command(
    label="Bottom Row",
    command=delete_row
)

del_menu.add_command(
    label="Top Row",
    command=lambda: delete_row(True)
)

del_menu.add_command(
    label="Right Column",
    command=delete_column
)

del_menu.add_command(
    label="Left Column",
    command=lambda: delete_column(True)
)

edit_menu.add_cascade(label="Delete", menu=del_menu)

menu_bar.add_cascade(
    label="Edit",
    menu=edit_menu
)

view_menu = tk.Menu(menu_bar, tearoff=False)

view_menu.add_command(
    label="Zoom in",
    command=lambda: zoom_grid(1.25),
    accelerator="="
)

root.bind("<equal>", lambda event: zoom_grid(1.25))

view_menu.add_command(
    label="Zoom out",
    command=lambda: zoom_grid(0.8),
    accelerator="-"
)

root.bind("<minus>", lambda event: zoom_grid(0.8))

view_menu.add_command(
    label="Reset",
    command=reset_view,
    accelerator="0"
)

root.bind("<Key-0>", lambda event: reset_view())

menu_bar.add_cascade(
    label="View",
    menu=view_menu
)

root.config(menu=menu_bar)


# --------------------
# Canvas events
# --------------------

##canvas.bind("<Configure>", resize_grid)
canvas.bind("<Button-1>", on_click)
canvas.bind("<B1-Motion>", on_drag)

# Initial drawing
root.after(0, redraw_grid)
root.mainloop()



# Note that adding or deleting a row will mess up the view. This needs to be fixed eventually.
