# BookScout

## Project Overview

BookScout is a Python-based desktop application designed to help users discover books through web scraping and API integration.

The application retrieves book information from the Books to Scrape website and uses the Open Library Search API to find additional book information. Users can view results, save their favourite books and export book records into CSV files.

## Features

- Web scraping to collect book titles, prices, ratings and availability.
- Open Library API integration for book searches.
- Asynchronous network operations using Python's asyncio and aiohttp.
- Desktop graphical interface developed using Tkinter.
- SQLite database for storing favourite books.
- CSV export functionality.
- Basic error handling for network and application operations.

## Technologies Used

- Python 3.13
- Tkinter
- aiohttp
- BeautifulSoup4
- Open Library API
- SQLite
- CSV

## Project Structure

```text
BookScout/
├── app/
│   ├── main.py
│   └── interface.py
├── services/
│   ├── scraper.py
│   └── book_api.py
├── database/
│   └── storage.py
├── docs/
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

1. Install Python 3.13 or later.
2. Open the project directory in a terminal.
3. Create a virtual environment:

   `python -m venv .venv`

4. Activate the environment:

   `.\.venv\Scripts\Activate.ps1`

5. Install the dependencies:

   `python -m pip install -r requirements.txt`

## Run the Application

Execute:

`python -m app.main`

## Data Sources

- Books to Scrape: https://books.toscrape.com/
- Open Library API: https://openlibrary.org/dev/docs/api/search

## Current Project Status

The desktop application has been implemented with web scraping, API integration, asynchronous operations, database storage and CSV export. Testing and final packaging are in progress.

## Academic Project

Developed as a Software Construction and Development semester project.