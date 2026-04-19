import asyncio
from dataclasses import dataclass

from bs4 import BeautifulSoup
from crawl4ai import AsyncWebCrawler


@dataclass
class GoogleSearchResult:
    title: str
    url: str
    snippet: str
    source: str


def extract_google_search_results(html_content) -> list[GoogleSearchResult]:
    """
    Extract search results from Google search HTML using BeautifulSoup.
    Parses actual HTML structure instead of markdown.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    results = []
    seen_urls = set()

    # Find all link elements that are likely search results
    # Google search results are typically in divs with multiple levels
    # Look for all <a> tags with href
    for link in soup.find_all("a", href=True):
        try:
            url = link.get("href", "").strip()

            # Filter URLs
            if not url or url.startswith("/") or url.startswith("javascript:"):
                continue

            # Skip Google's own pages and common non-result domains
            skip_domains = [
                "google.",
                "accounts.google",
                "support.google",
                "policies.google",
                "translate.google",
                "youtube.com",
                "facebook.com",
                "twitter.com",
                "instagram.com",
                "pinterest.com",
            ]
            if any(domain in url.lower() for domain in skip_domains):
                continue

            # Skip if we've seen this URL
            if url in seen_urls:
                continue
            seen_urls.add(url)

            # Get link text as title
            title = link.get_text(strip=True)

            # Skip very short or empty titles
            if not title or len(title) < 5:
                continue

            # Extract source/domain from URL
            try:
                from urllib.parse import urlparse

                parsed = urlparse(url)
                source = parsed.netloc.replace("www.", "")
            except:
                source = ""

            if not source:
                continue

            # Find snippet - look in parent containers for nearby text
            snippet = ""
            parent = link.parent

            # Walk up the DOM tree to find a container with the result data
            for _ in range(5):
                if parent is None:
                    break

                # Look for text content in siblings or children
                parent_text = parent.get_text(strip=True)

                # Extract snippet - text that's meaningful but not too long
                # Find the specific snippet text by looking for divs/spans near the link
                descendant_divs = parent.find_all("div", recursive=False)
                for div in descendant_divs:
                    div_text = div.get_text(strip=True)
                    # Look for descriptive text (usually 30-500 characters)
                    if len(div_text) > 30 and len(div_text) < 500 and div_text != title:
                        if not div_text.startswith("http"):
                            snippet = div_text
                            break

                if snippet:
                    break

                parent = parent.parent

            # Add result
            if title and url and source:
                results.append(
                    GoogleSearchResult(
                        title=title, url=url, snippet=snippet, source=source
                    )
                )

        except Exception as e:
            continue

    return results


async def crawl_google_search(query) -> list[GoogleSearchResult]:
    async with AsyncWebCrawler() as crawler:
        url = f"https://www.google.com/search?q={query}&num=10&hl=en&gl=us&start=0"
        result = await crawler.arun(url=url)
        content = result.cleaned_html if result.cleaned_html else result.markdown
        return extract_google_search_results(content)


async def main():
    query = "What is the latest price of SMCI?"
    results = await crawl_google_search(query)
    print(f"Found {len(results)} search results\n")

    if results:
        for i, result in enumerate(results, 1):
            print(f"{i}. {result.title}")
            print(f"   Source: {result.source}")
            print(f"   URL: {result.url}")
            if result.snippet:
                snippet_preview = (
                    result.snippet if len(result.snippet) > 100 else result.snippet
                )
                print(f"   Snippet: {snippet_preview}")
            print()
    else:
        print("No results found.")


# Run the async main function
if __name__ == "__main__":
    asyncio.run(main())
