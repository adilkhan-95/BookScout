import asyncio
import csv
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from services.scraper import scrape_books
from services.book_api import search_books
from database.storage import add_favourite, get_favourites


class BookScoutApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BookScout - Book Discovery")
        self.root.geometry("1050x650")
        self.root.minsize(800, 500)

        self.current_books = []

        self.build_interface()

    def build_interface(self):
        heading = ttk.Label(
            self.root,
            text="BookScout",
            font=("Arial", 25, "bold")
        )
        heading.pack(pady=(15, 3))

        subtitle = ttk.Label(
            self.root,
            text="Discover books using web scraping and Open Library API"
        )
        subtitle.pack(pady=(0, 15))

        search_frame = ttk.Frame(self.root)
        search_frame.pack(fill="x", padx=20, pady=10)

        ttk.Label(search_frame, text="Search book:").pack(side="left")

        self.search_entry = ttk.Entry(search_frame, width=35)
        self.search_entry.pack(side="left", padx=10)
        self.search_entry.bind("<Return>", lambda event: self.search_books())

        self.search_button = ttk.Button(
            search_frame,
            text="Search",
            command=self.search_books
        )
        self.search_button.pack(side="left", padx=5)

        self.scrape_button = ttk.Button(
            search_frame,
            text="Browse Catalogue",
            command=self.browse_catalogue
        )
        self.scrape_button.pack(side="left", padx=5)

        self.favourites_button = ttk.Button(
            search_frame,
            text="View Favourites",
            command=self.show_favourites
        )
        self.favourites_button.pack(side="left", padx=5)

        columns = ("source", "title", "author", "details")

        self.table = ttk.Treeview(
            self.root,
            columns=columns,
            show="headings"
        )

        self.table.heading("source", text="Source")
        self.table.heading("title", text="Book Title")
        self.table.heading("author", text="Author / Price")
        self.table.heading("details", text="Year / Rating / Availability")

        self.table.column("source", width=130)
        self.table.column("title", width=330)
        self.table.column("author", width=200)
        self.table.column("details", width=300)

        scrollbar = ttk.Scrollbar(
            self.root,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(20, 0),
            pady=10
        )

        scrollbar.pack(
            side="left",
            fill="y",
            padx=(0, 20),
            pady=10
        )

        action_frame = ttk.Frame(self.root)
        action_frame.pack(fill="x", padx=20, pady=10)

        ttk.Button(
            action_frame,
            text="Save Selected Favourite",
            command=self.save_favourite
        ).pack(side="left", padx=5)

        ttk.Button(
            action_frame,
            text="Export CSV",
            command=self.export_csv
        ).pack(side="left", padx=5)

        self.status = ttk.Label(
            self.root,
            text="Ready. Search for a book or browse the catalogue."
        )
        self.status.pack(anchor="w", padx=25, pady=10)

    def clear_table(self):
        for item in self.table.get_children():
            self.table.delete(item)

        self.current_books = []

    def set_loading(self, loading, message):
        state = "disabled" if loading else "normal"

        self.search_button.config(state=state)
        self.scrape_button.config(state=state)
        self.favourites_button.config(state=state)

        self.status.config(text=message)

    def run_async_task(self, task_function):
        threading.Thread(
            target=self._background_worker,
            args=(task_function,),
            daemon=True
        ).start()

    def _background_worker(self, task_function):
        try:
            result = asyncio.run(task_function())

            self.root.after(
                0,
                lambda: self.display_results(result)
            )

        except Exception as error:
            self.root.after(
                0,
                lambda: self.show_error(str(error))
            )

    def search_books(self):
        query = self.search_entry.get().strip()

        if not query:
            messagebox.showwarning(
                "Search required",
                "Please enter a book title or keyword."
            )
            return

        self.clear_table()
        self.set_loading(True, "Searching Open Library and scraping catalogue...")

        async def search_both_sources():
            api_task = search_books(query)
            scraper_task = scrape_books()

            api_result, scraped_result = await asyncio.gather(
                api_task,
                scraper_task,
                return_exceptions=True
            )

            results = []

            if not isinstance(api_result, Exception):
                for book in api_result:
                    results.append({
                        "source": "Open Library",
                        "title": book["title"],
                        "author": book["author"],
                        "details": str(book["year"])
                    })

            if not isinstance(scraped_result, Exception):
                for book in scraped_result:
                    if query.lower() in book["title"].lower():
                        results.append({
                            "source": "Web Catalogue",
                            "title": book["title"],
                            "author": book["price"],
                            "details": (
                                f"Rating: {book['rating']} | "
                                f"{book['availability']}"
                            )
                        })

            if not results:
                errors = []
                if isinstance(api_result, Exception):
                    errors.append(f"API: {api_result}")
                if isinstance(scraped_result, Exception):
                    errors.append(f"Catalogue: {scraped_result}")

                if errors:
                    raise RuntimeError(" | ".join(errors))

            return results

        self.run_async_task(search_both_sources)

    def browse_catalogue(self):
        self.clear_table()
        self.set_loading(True, "Loading catalogue from Books to Scrape...")

        async def get_catalogue():
            books = await scrape_books()

            return [
                {
                    "source": "Web Catalogue",
                    "title": book["title"],
                    "author": book["price"],
                    "details": (
                        f"Rating: {book['rating']} | "
                        f"{book['availability']}"
                    )
                }
                for book in books
            ]

        self.run_async_task(get_catalogue)

    def display_results(self, books):
        self.current_books = books

        for book in books:
            self.table.insert(
                "",
                "end",
                values=(
                    book["source"],
                    book["title"],
                    book["author"],
                    book["details"]
                )
            )

        self.set_loading(
            False,
            f"Found {len(books)} book records."
        )

    def show_error(self, error):
        self.set_loading(False, "An error occurred.")
        messagebox.showerror("BookScout Error", error)

    def save_favourite(self):
        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No selection",
                "Please select a book first."
            )
            return

        values = self.table.item(selected[0], "values")

        try:
            add_favourite(
                title=values[1],
                author=values[2],
                source=values[0],
                details=values[3]
            )

            messagebox.showinfo(
                "Saved",
                "Book saved to your favourites."
            )

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    def show_favourites(self):
        self.clear_table()

        try:
            favourites = get_favourites()

            books = [
                {
                    "source": row[2],
                    "title": row[0],
                    "author": row[1],
                    "details": row[3]
                }
                for row in favourites
            ]

            self.display_results(books)

        except Exception as error:
            self.show_error(str(error))

    def export_csv(self):
        if not self.current_books:
            messagebox.showwarning(
                "No data",
                "There are no books to export."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="bookscout_books.csv"
        )

        if not file_path:
            return

        try:
            with open(
                file_path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "source",
                        "title",
                        "author",
                        "details"
                    ]
                )

                writer.writeheader()
                writer.writerows(self.current_books)

            messagebox.showinfo(
                "Export successful",
                f"Books exported successfully:\n{file_path}"
            )

        except OSError as error:
            messagebox.showerror("Export Error", str(error))
