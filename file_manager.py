
import os
import shutil
import fnmatch
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
from datetime import datetime


CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".csv",
                  ".xlsx", ".xls", ".ppt", ".pptx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Code": [".py", ".html", ".css", ".js", ".java", ".cpp"]
}

BASE_DIR = Path(__file__).resolve().parent
current_folder = BASE_DIR / "test_files"
current_folder.mkdir(exist_ok=True)


def get_category(extension):
    for category, extensions in CATEGORIES.items():
        if extension.lower() in extensions:
            return category
    return "Others"


def unique_path(destination):
    destination = Path(destination)
    candidate = destination
    count = 1

    while candidate.exists() or candidate.is_symlink():
        candidate = destination.with_name(
            f"{destination.stem}_{count}{destination.suffix}"
        )
        count += 1

    return candidate


def valid_name(name):
    return (
        bool(name)
        and name not in (".", "..")
        and not any(char in name for char in '<>:"/\\|?*')
        and not name.endswith((" ", "."))
    )


def refresh_files(event=None):
    for item in tree.get_children():
        tree.delete(item)

    pattern = search_var.get().strip() or "*"
    files = []

    try:
        for path in current_folder.iterdir():
            if path.is_symlink():
                continue

            if not fnmatch.fnmatch(
                path.name.lower(), pattern.lower()
            ):
                continue

            info = path.stat()

            files.append({
                "name": path.name,
                "type": "Folder" if path.is_dir()
                        else path.suffix.lower() or "File",
                "size": 0 if path.is_dir() else info.st_size,
                "modified": info.st_mtime,
                "folder": path.is_dir()
            })

        sort_option = sort_var.get()

        if sort_option == "File Size":
            files.sort(key=lambda x: x["size"], reverse=True)
        elif sort_option == "Modified Date":
            files.sort(key=lambda x: x["modified"], reverse=True)
        elif sort_option == "Extension":
            files.sort(key=lambda x: x["type"])
        else:
            files.sort(key=lambda x: x["name"].lower())

        for file in files:
            size = "-" if file["folder"] else (
                f'{file["size"] / 1024:.2f} KB'
            )

            modified = datetime.fromtimestamp(
                file["modified"]
            ).strftime("%d-%m-%Y %H:%M")

            tree.insert("", "end", values=(
                file["name"],
                file["type"],
                size,
                modified
            ))

        folder_var.set(str(current_folder))
        status_var.set(f"Total items displayed: {len(files)}")

    except OSError as error:
        messagebox.showerror("Error", str(error))


def browse_folder():
    global current_folder

    folder = filedialog.askdirectory()

    if folder:
        current_folder = Path(folder)
        refresh_files()


def selected_paths():
    paths = []

    for item in tree.selection():
        name = tree.item(item, "values")[0]
        path = current_folder / name

        if path.exists() and not path.is_symlink():
            paths.append(path)

    if not paths:
        messagebox.showwarning(
            "Selection Required",
            "Please select at least one item."
        )

    return paths


def open_folder(event=None):
    global current_folder

    selection = tree.selection()

    if selection:
        name = tree.item(selection[0], "values")[0]
        path = current_folder / name

        if path.is_dir() and not path.is_symlink():
            current_folder = path
            refresh_files()


def parent_folder():
    global current_folder
    current_folder = current_folder.parent
    refresh_files()


def organize_files():
    try:
        files = [
            path for path in current_folder.iterdir()
            if path.is_file() and not path.is_symlink() and path.resolve() != type(path)(__file__).resolve()
        ]
    except OSError as error:
        messagebox.showerror("Error", str(error))
        return

    if not files:
        messagebox.showinfo("Information", "No files to organize.")
        return

    if not messagebox.askyesno(
        "Confirm Organization",
        f"Organize {len(files)} files in:\n"
        f"{current_folder}\n\nContinue?"
    ):
        return

    count = 0
    errors = []

    for path in files:
        try:
            category = get_category(path.suffix)
            folder = current_folder / category

            if folder.is_symlink():
                raise OSError("Category folder is a symbolic link.")

            folder.mkdir(exist_ok=True)

            destination = unique_path(folder / path.name)
            shutil.move(str(path), str(destination))
            count += 1

        except OSError as error:
            errors.append(f"{path.name}: {error}")

    refresh_files()

    message = f"{count} files organized successfully."

    if errors:
        message += "\n\nErrors:\n" + "\n".join(errors)

    messagebox.showinfo("Organization Complete", message)


def create_file():
    name = simpledialog.askstring(
        "Create File",
        "Enter filename with extension:"
    )

    if name is None:
        return

    if not valid_name(name):
        messagebox.showerror("Error", "Invalid filename.")
        return

    try:
        path = current_folder / name

        with path.open("x", encoding="utf-8"):
            pass

        refresh_files()
        messagebox.showinfo("Success", "File created successfully.")

    except OSError as error:
        messagebox.showerror("Error", str(error))


def create_folder():
    name = simpledialog.askstring(
        "Create Folder",
        "Enter folder name:"
    )

    if name is None:
        return

    if not valid_name(name):
        messagebox.showerror("Error", "Invalid folder name.")
        return

    try:
        (current_folder / name).mkdir()
        refresh_files()
        messagebox.showinfo("Success", "Folder created successfully.")

    except OSError as error:
        messagebox.showerror("Error", str(error))


def rename_item():
    paths = selected_paths()

    if not paths:
        return

    if len(paths) != 1:
        messagebox.showwarning(
            "Warning", "Select only one item to rename."
        )
        return

    old_path = paths[0]

    new_name = simpledialog.askstring(
        "Rename",
        "Enter new name:",
        initialvalue=old_path.name
    )

    if new_name is None or new_name == old_path.name:
        return

    if not valid_name(new_name):
        messagebox.showerror("Error", "Invalid name.")
        return

    new_path = current_folder / new_name

    if new_path.exists() or new_path.is_symlink():
        messagebox.showerror("Error", "This name already exists.")
        return

    try:
        old_path.rename(new_path)
        refresh_files()
        messagebox.showinfo("Success", "Item renamed successfully.")

    except OSError as error:
        messagebox.showerror("Error", str(error))


def transfer_files(move=False):
    paths = selected_paths()

    if not paths:
        return

    if any(path.is_dir() for path in paths):
        messagebox.showwarning(
            "Warning",
            "Please select files only for batch operations."
        )
        return

    destination = filedialog.askdirectory(
        title="Select Destination Folder"
    )

    if not destination:
        return

    destination = Path(destination)
    action = "Move" if move else "Copy"

    if destination.resolve() == current_folder.resolve():
        messagebox.showwarning(
            "Warning", "Choose a different destination folder."
        )
        return

    if not messagebox.askyesno(
        f"Confirm {action}",
        f"{action} {len(paths)} files to:\n{destination}?"
    ):
        return

    count = 0
    errors = []

    for path in paths:
        try:
            target = unique_path(destination / path.name)

            if move:
                shutil.move(str(path), str(target))
            else:
                shutil.copy2(path, target)

            count += 1

        except OSError as error:
            errors.append(f"{path.name}: {error}")

    refresh_files()

    message = f"{count} files processed successfully."

    if errors:
        message += "\n\nErrors:\n" + "\n".join(errors)

    messagebox.showinfo("Operation Complete", message)


def delete_files():
    paths = selected_paths()

    if not paths:
        return

    if any(path.is_dir() for path in paths):
        messagebox.showwarning(
            "Safety Warning",
            "Folder deletion is disabled. Select files only."
        )
        return

    names = "\n".join(path.name for path in paths)

    if not messagebox.askyesno(
        "Confirm Permanent Deletion",
        f"Permanently delete these files?\n\n{names}\n\n"
        "This action cannot be undone.",
        icon="warning"
    ):
        return

    count = 0
    errors = []

    for path in paths:
        try:
            path.unlink()
            count += 1

        except OSError as error:
            errors.append(f"{path.name}: {error}")

    refresh_files()

    message = f"{count} files deleted successfully."

    if errors:
        message += "\n\nErrors:\n" + "\n".join(errors)

    messagebox.showinfo("Delete Complete", message)


def clear_search():
    search_var.set("")
    refresh_files()


# ---------------- GUI ----------------

root = tk.Tk()
root.title("Automated File Manager")
root.geometry("1150x750")
root.minsize(900, 600)
root.configure(bg="#111827")

folder_var = tk.StringVar()
search_var = tk.StringVar()
sort_var = tk.StringVar(value="Name")
status_var = tk.StringVar()

tk.Label(
    root,
    text="AUTOMATED FILE MANAGER",
    font=("Arial", 28, "bold"),
    bg="#111827",
    fg="white"
).pack(pady=(20, 8))

tk.Label(
    root,
    text="Organize, search and manage your files efficiently",
    font=("Arial", 13),
    bg="#111827",
    fg="#cbd5e1"
).pack(pady=(0, 20))


def make_button(parent, text, command, color):
    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg="white",
        font=("Arial", 11, "bold"),
        padx=12,
        pady=10,
        cursor="hand2"
    )
    button.pack(side="left", padx=4, pady=5)
    return button


folder_frame = tk.Frame(root, bg="#1e293b")
folder_frame.pack(fill="x", padx=20, pady=5)

make_button(folder_frame, "Browse Folder", browse_folder, "#2563eb")
make_button(folder_frame, "Go Back", parent_folder, "#475569")
make_button(folder_frame, "Refresh", refresh_files, "#475569")

tk.Entry(
    folder_frame,
    textvariable=folder_var,
    font=("Arial", 11),
    state="readonly"
).pack(side="left", fill="x", expand=True, padx=10)


search_frame = tk.Frame(root, bg="#1e293b")
search_frame.pack(fill="x", padx=20, pady=10)

tk.Label(
    search_frame,
    text="Search:",
    bg="#1e293b",
    fg="white",
    font=("Arial", 12, "bold")
).pack(side="left", padx=10)

search_entry = tk.Entry(
    search_frame,
    textvariable=search_var,
    font=("Arial", 12),
    width=25
)
search_entry.pack(side="left", padx=5)
search_entry.bind("<KeyRelease>", refresh_files)

make_button(search_frame, "Clear", clear_search, "#475569")

tk.Label(
    search_frame,
    text="Sort By:",
    bg="#1e293b",
    fg="white",
    font=("Arial", 12, "bold")
).pack(side="left", padx=15)

sort_box = ttk.Combobox(
    search_frame,
    textvariable=sort_var,
    values=["Name", "File Size", "Modified Date", "Extension"],
    state="readonly",
    width=18
)
sort_box.pack(side="left", padx=5)
sort_box.bind("<<ComboboxSelected>>", refresh_files)


action_frame = tk.Frame(root, bg="#111827")
action_frame.pack(pady=10)

make_button(action_frame, "Auto Organize", organize_files, "#059669")
make_button(action_frame, "New File", create_file, "#2563eb")
make_button(action_frame, "New Folder", create_folder, "#2563eb")
make_button(action_frame, "Rename", rename_item, "#7c3aed")
make_button(action_frame, "Copy", lambda: transfer_files(), "#0891b2")
make_button(action_frame, "Move", lambda: transfer_files(True), "#d97706")
make_button(action_frame, "Delete", delete_files, "#dc2626")


table_frame = tk.Frame(root)
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

style = ttk.Style()
style.configure("Treeview", font=("Arial", 11), rowheight=32)
style.configure("Treeview.Heading", font=("Arial", 11, "bold"))

columns = ("Name", "Type", "Size", "Modified")

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="extended"
)

for column in columns:
    tree.heading(column, text=column)

tree.column("Name", width=350)
tree.column("Type", width=130, anchor="center")
tree.column("Size", width=130, anchor="center")
tree.column("Modified", width=220, anchor="center")

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
tree.pack(fill="both", expand=True)
tree.bind("<Double-1>", open_folder)

tk.Label(
    root,
    text="Wildcard examples: *.pdf | *.jpg | report* | *",
    bg="#111827",
    fg="#94a3b8",
    font=("Arial", 11)
).pack(pady=5)

tk.Label(
    root,
    textvariable=status_var,
    bg="#111827",
    fg="#34d399",
    font=("Arial", 12, "bold")
).pack(pady=(5, 15))

refresh_files()
root.mainloop()
