import aiohttp
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"


async def scrape_books():
    """Fetch books from the Books to Scrape website."""

    books = []

    timeout = aiohttp.ClientTimeout(total=20)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(BASE_URL) as response:
                response.raise_for_status()
                html = await response.text()

        soup = BeautifulSoup(html, "html.parser")

        for item in soup.select("article.product_pod"):
            title_element = item.select_one("h3 a")
            price_element = item.select_one(".price_color")
            availability_element = item.select_one(".availability")
            rating_element = item.select_one(".star-rating")

            if not title_element:
                continue

            rating = "Not available"

            if rating_element:
                classes = rating_element.get("class", [])
                rating = next(
                    (value for value in classes if value != "star-rating"),
                    "Not available"
                )

            books.append({
                "title": title_element.get("title", "Unknown title"),
                "price": price_element.get_text(strip=True)
                if price_element else "Unknown",
                "availability": availability_element.get_text(strip=True)
                if availability_element else "Unknown",
                "rating": rating
            })

        return books

    except aiohttp.ClientError as error:
        raise RuntimeError(f"Could not connect to the book website: {error}")

    except Exception as error:
        raise RuntimeError(f"An error occurred while scraping: {error}")
