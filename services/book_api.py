import aiohttp

API_URL = "https://openlibrary.org/search.json"


async def search_books(query):
    """Search for books using the Open Library API."""

    if not query or not query.strip():
        return []

    params = {
        "q": query.strip(),
        "limit": 10
    }

    timeout = aiohttp.ClientTimeout(total=20)

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(API_URL, params=params) as response:
                response.raise_for_status()
                data = await response.json()

        results = []

        for book in data.get("docs", []):
            results.append({
                "title": book.get("title", "Unknown title"),
                "author": ", ".join(book.get("author_name", []))
                if book.get("author_name") else "Unknown author",
                "year": book.get("first_publish_year", "Unknown"),
                "key": book.get("key", "")
            })

        return results

    except aiohttp.ClientError as error:
        raise RuntimeError(f"Open Library connection failed: {error}")

    except Exception as error:
        raise RuntimeError(f"API search failed: {error}")
