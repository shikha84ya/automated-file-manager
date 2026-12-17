# Automated File Manager

## Project Overview

Automated File Manager is a Python-based desktop application designed to organize, search, sort, and manage files efficiently using a graphical user interface.

## Features

- Automatic file organization based on file extensions.
- Create new files and folders.
- Rename files and folders.
- Batch copy and move operations.
- File deletion with safety confirmation.
- Wildcard-based file searching.
- Sorting by name, file size, modification date, and extension.
- Folder navigation and refresh functionality.
- Protection against automatically moving the application's own source file.
- User-friendly dark-themed GUI.

## File Categories

| Category | Example Extensions |
|---|---|
| Documents | .txt, .pdf |
| Images | .jpg, .png |
| Videos | .mp4 |
| Archives | .zip |
| Audio | .mp3 |
| Code | .py |
| Others | Unrecognized extensions |

## Technologies Used

- Python 3.10
- Tkinter
- pathlib
- shutil

## How to Run

1. Install Python 3.
2. Download or clone this repository.
3. Open the project folder in a terminal.
4. Run the following command:

   `python file_manager.py`

## How to Use

1. Launch the application.
2. Click Browse Folder to select a directory.
3. Click Auto Organize to categorize files.
4. Use the file management buttons to create, rename, copy, move, or delete files.
5. Use the search bar and sorting options to locate files efficiently.

## Wildcard Search Examples

- `*.pdf` — Find PDF files.
- `*.jpg` — Find JPG images.
- `report*` — Find files starting with report.

## Testing

Basic manual testing was performed for file creation, folder creation, renaming, batch copying, batch moving, deletion confirmation, wildcard searching, automatic organization, sorting, and source file protection during automatic organization.

## Safety Note

Always verify the selected directory before performing file operations. Test the application using dummy files before managing important personal files.

## Conclusion

This project demonstrates Python GUI development, file handling, directory management, automation, and practical problem-solving skills.