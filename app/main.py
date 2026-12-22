import tkinter as tk

from app.interface import BookScoutApp
from database.storage import initialize_database


def main():
    initialize_database()

    root = tk.Tk()
    BookScoutApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
