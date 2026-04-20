import asyncio
import re
from dataclasses import dataclass, field
from typing import Optional
from urllib.parse import urlparse

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, CacheMode

from crawlers.google_search import crawl_google_search


@dataclass
class ToolDefinition:
    """Tool definition for Ollama"""

    type: str = "function"
    function: dict | None = None

    def to_dict(self):
        return {"type": self.type, "function": self.function}


@dataclass
class PageContent:
    """Represents extracted content from a single page."""

    url: str
    source: str
    content: str


@dataclass
class PageFetchResult:
    """Result from fetching a single page."""

    url: str
    source: str
    success: bool
    content: Optional[str] = None
    warning: Optional[str] = None


@dataclass
class SearchResponse:
    """Response model for search operations."""

    content: str
    warnings: list[str] = field(default_factory=list)
    is_complete: bool = False

    def to_dict(self) -> dict:
        """Convert to dict for compatibility."""
        return {
            "content": self.content,
            "warnings": self.warnings,
            "is_complete": self.is_complete,
        }


@dataclass
class FetchResponse:
    """Response model for fetch operations."""

    content: str
    warnings: list[str] = field(default_factory=list)
    is_complete: bool = False

    def to_dict(self) -> dict:
        """Convert to dict for compatibility."""
        return {
            "content": self.content,
            "warnings": self.warnings,
            "is_complete": self.is_complete,
        }


# Tool definitions for Ollama
web_search_tool = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": """Search the internet for information. Use when needing to find multiple sources or research a topic.

CRITICAL RULES for tool usage:
- Only cite URLs that are returned in search results
- Never fabricate, guess, or invent URLs
- Always include [Source: URL] in your response for every claim
- Never use links that weren't in the actual search results
- Every factual claim must be attributed to a returned source

Returns: Multiple relevant pages with proper citations and verified URLs.""",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "The search query"}
            },
            "required": ["query"],
        },
    },
}

web_fetch_tool = {
    "type": "function",
    "function": {
        "name": "web_fetch",
        "description": """Fetch and extract content from a specific URL for direct reference.

CRITICAL RULES for tool usage:
- URL must be real and valid (http:// or https://, valid domain)
- Only use URLs provided by user or found in search results
- Never fabricate, synthesize, or guess URLs
- Always cite [Source: URL] when using fetched content
- If URL validation fails, acknowledge the error to the user
- Refuse invalid or suspicious URLs

Use when: user provides a direct link, asks to 'check this link', 'read this page', or 'summarize this URL'.""",
        "parameters": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to fetch. Must be a real, valid URL (http:// or https://)",
                }
            },
            "required": ["url"],
        },
    },
}

# fmt: off
# Domains to blacklist (junk/meta pages)
BLACKLIST_DOMAINS = {
    'duckduckgo.com', 'google.com', 'bing.com', 'reddit.com/r/',
    'ads.', 'ads-', 'tracking', 'doubleclick', 'facebook.com', 'twitter.com',
    'instagram.com', 'tiktok.com', 'linkedin.com', 'pinterest.com',
    'apps.apple.com', 'play.google.com', 'github.com/github', 
    'github.com/settings', 'github.com/login', 'github.com/signup',
    # CDN and design tools
    'cdn.', 'cloudflare.', 'cloudfront', 'googleapis.com', 'gstatic.com',
    'fonts.google.com', 'fonts.', 'typekit.', 'typeface', 'fontawesome',
    'bootstrap.', 'bootstrap-', 'tailwindcss', 'material-ui',
    # Analytics, ads, trackers
    'analytics', 'googletagmanager', 'facebook.com/tr', 'twitter.com/i/',
    'segment.', 'mixpanel', 'amplitude', 'intercom',
    # Social/platform ads
    'youtube.com/ads', 'twitch.tv/ads', 'spotify.com/ads',
    # Other junk
    'gravatar', 'discordapp.com', 'slack.com/api', 'notion.so/api',
}

BLACKLIST_PATHS = {
    '/privacy', '/privacypolicy', '/terms', '/termsofservice',
    '/contact', '/about', '/help', '/support', '/faq', '/settings',
    '/signin', '/login', '/signup', '/register', '/auth',
    '/cookie', '/consent', '/ads', '/advertise', '/legal',
    '/accessibility', '/careers', '/press', '/blog',
    '/api', '/docs/', '/swagger', '/graphql', '/rest/',
    '/download', '/app', '/extension', '/plugin',
}

BLACKLIST_EXTENSIONS = {
    '.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.svg',
    '.woff', '.woff2', '.ttf', '.eot', '.ico', '.pdf',
}

# Whitelist good domains (prioritize these)
GOOD_DOMAINS = {
    'wikipedia.org', 'github.com', 'stackoverflow.com', 'medium.com',
    'dev.to', 'arxiv.org', 'scholar.google.com', 'researchgate.net',
    'pubmed.ncbi.nlm.nih.gov', 'sciencedirect.com', 'nature.com',
}
# fmt: on


def is_valid_content_url(url: str) -> bool:
    """Quick check if URL is likely a content page, not meta/nav."""
    if not url or len(url) < 15:
        return False

    url_lower = url.lower()

    # Reject obvious non-content URLs
    if url_lower.endswith(tuple(BLACKLIST_EXTENSIONS)):
        return False

    # Reject if contains mailto, tel, javascript
    if any(x in url_lower for x in ["mailto:", "tel:", "javascript:", "data:", "#"]):
        return False

    # Blacklist specific domains/patterns
    for bad in BLACKLIST_DOMAINS:
        if bad in url_lower:
            return False

    # Blacklist specific paths
    for bad_path in BLACKLIST_PATHS:
        if bad_path in url_lower:
            return False

    return True


def sort_urls_by_quality(urls: list) -> list:
    """Sort URLs by quality - good domains first."""
    good_urls = []
    other_urls = []

    for url in urls:
        url_lower = url.lower()
        is_good = any(domain in url_lower for domain in GOOD_DOMAINS)

        if is_good:
            good_urls.append(url)
        else:
            other_urls.append(url)

    return good_urls + other_urls


def extract_content_urls(text: str) -> list:
    """
    Extract URLs from search results.
    Filters out junk URLs aggressively and sorts by quality.
    """
    url_pattern = r'https?://[^\s\)\]"\']+'
    urls = re.findall(url_pattern, text)

    # Filter valid content URLs only
    valid_urls = []
    seen = set()

    for url in urls:
        # Clean up URL (remove trailing punctuation)
        url = url.rstrip(".,;:!?)}\]")

        if url not in seen and is_valid_content_url(url):
            seen.add(url)
            valid_urls.append(url)

    # Sort by quality - good domains first
    return sort_urls_by_quality(valid_urls)


crawler_config = CrawlerRunConfig(
    # Exclude elements from markdown
    excluded_tags=["nav", "footer", "aside"],
    # only_text=True,
    # css_selector="section.layout__main",
    css_selector="body",
    # target_elements=["section.layout__main"],
    remove_forms=True,
    ignore_body_visibility=False,
    magic=True,
    exclude_external_links=True,
    # exclude_internal_links=True,
    exclude_external_images=True,
    exclude_all_images=True,
    word_count_threshold=5,
    max_retries=3,
    cache_mode=CacheMode.DISABLED,
    remove_overlay_elements=True,
    remove_consent_popups=True,
)


def validate_url(url: str) -> bool:
    """
    Validate that URL is a proper, real URL format.
    Never accept made-up or fake URLs.
    """
    if not url or not isinstance(url, str):
        return False

    url_lower = url.lower()

    # Must start with http:// or https://
    if not (url_lower.startswith("http://") or url_lower.startswith("https://")):
        return False

    # Must have a valid domain
    try:
        parsed = urlparse(url)

        # Domain must exist and have at least one dot
        if not parsed.netloc or "." not in parsed.netloc:
            return False

        # Reject localhost and internal networks
        if parsed.netloc.startswith(("localhost", "127.", "192.168", "10.", "172.")):
            return False

        # Must not be suspiciously short or obviously fake
        if len(parsed.netloc) < 4:
            return False

        return True
    except Exception:
        return False


def is_content_sufficient(content: str, min_length: int = 150) -> tuple[bool, str]:
    """
    Check if content is sufficient and complete.
    Adjusted for aggressive cleaning (magic=True + word_count_threshold).

    Returns (is_sufficient, quality_message)

    Note: min_length reduced from 200 to 150 chars since aggressive cleaning
    removes boilerplate, making valid pages shorter but denser.
    """
    if not content:
        return False, "No content found"

    content_length = len(content)

    if content_length < min_length:
        return (
            False,
            f"Content too short ({content_length} chars, need at least {min_length})",
        )

    # Check for common incomplete patterns
    if "403 Forbidden" in content or "404 Not Found" in content:
        return False, "Access denied or page not found"

    if "Please enable JavaScript" in content or "JavaScript required" in content:
        return False, "Page requires JavaScript rendering (inaccessible)"

    if len(content.split()) < 40:
        return (
            False,
            f"Insufficient meaningful content (only {len(content.split())} words)",
        )

    return True, "Content sufficient"


def distinct_urls(urls: list) -> list:
    """
    Return distinct URLs while preserving order.
    If 2 urls are same except query params, keep the first one.
    For now also ignore same domain
    """
    seen = set()
    seen_domains = set()
    distinct = []
    for url in urls:
        url_no_query = url.split("?")[0]
        url_no_query = url_no_query.split("#")[0]  # Also remove fragments
        domain = urlparse(url).netloc.replace("www.", "")
        if url_no_query not in seen and domain not in seen_domains:
            seen.add(url_no_query)
            seen_domains.add(domain)
            distinct.append(url)
    return distinct


async def deep_search_internet(query: str, max_pages: int) -> SearchResponse:
    """
    Fast search focused on getting real content, not meta pages.
    Uses multiple search strategies to find results.

    Args:
        query: The search query
        max_pages: Maximum number of content pages to visit (3 is good for speed)

    Returns:
        SearchResponse with content, warnings, and completion status
    """
    try:
        visited_urls = set()
        all_content: list[PageContent] = []
        warnings: list[str] = []

        found_urls = []

        try:
            search_result = await crawl_google_search(query)
            found_urls = distinct_urls([r.url for r in search_result])
        except Exception as e:
            warnings.append(f"⚠️  Search failed: {str(e)}")

        if not found_urls:
            return SearchResponse(
                content="❌ Could not find search results. Try a different query or check your internet connection.",
                warnings=["No search results found"],
                is_complete=False,
            )

        async with AsyncWebCrawler() as crawler:
            # Step 2: Visit top pages in parallel (fast and focused)
            async def fetch_page(url: str, index: int) -> Optional[PageFetchResult]:
                """Fetch a single page asynchronously with aggressive content cleaning."""
                if url in visited_urls:
                    return None

                visited_urls.add(url)

                try:
                    domain = urlparse(url).netloc.replace("www.", "")
                    print(f"   📖 [{index}] Fetching {url}", flush=True)

                    page_result = await crawler.arun(url=url, config=crawler_config)

                    if page_result and page_result.markdown:
                        content = page_result.markdown

                        # Validate content quality
                        is_sufficient, quality_msg = is_content_sufficient(content)

                        if is_sufficient:
                            return PageFetchResult(
                                url=url,
                                source=domain,
                                content=content,
                                success=True,
                            )
                        else:
                            return PageFetchResult(
                                url=url,
                                source=domain,
                                success=False,
                                warning=f"⚠️  {domain}: {quality_msg}",
                            )
                    else:
                        return PageFetchResult(
                            url=url,
                            source=domain,
                            success=False,
                            warning=f"⚠️  {domain}: No content extracted",
                        )

                except Exception as e:
                    domain = urlparse(url).netloc.replace("www.", "")
                    return PageFetchResult(
                        url=url,
                        source=domain,
                        success=False,
                        warning=f"⚠️  URL fetch failed: {str(e)}",
                    )

            # Fetch all pages in parallel
            fetch_tasks = [
                fetch_page(url, i) for i, url in enumerate(found_urls[:max_pages], 1)
            ]

            results = await asyncio.gather(*fetch_tasks)

            # Process results
            failed_fetches = 0
            for result in results:
                if result is None:
                    continue

                if result.success and result.content:
                    all_content.append(
                        PageContent(
                            url=result.url,
                            source=result.source,
                            content=result.content,
                        )
                    )
                else:
                    if result.warning:
                        warnings.append(result.warning)
                    failed_fetches += 1

            # Check if results are complete
            is_complete = len(all_content) >= max_pages and failed_fetches == 0

            # Compile results
            if all_content:
                result_text = f"**Search Results for '{query}':**\n\n"

                for i, item in enumerate(all_content, 1):
                    result_text += f"**[{i}] {item.source}**\n"
                    result_text += f"{item.content}\n\n"
                    result_text += f"[Source: {item.url}]\n\n"

                return SearchResponse(
                    content=result_text,
                    warnings=warnings,
                    is_complete=is_complete,
                )
            else:
                return SearchResponse(
                    content=f"Could not retrieve detailed results for: {query}",
                    warnings=warnings,
                    is_complete=False,
                )

    except Exception as e:
        return SearchResponse(
            content=f"Search error: {str(e)}",
            warnings=[f"Search exception: {str(e)}"],
            is_complete=False,
        )


async def search_internet(query: str, num_results: int = 5) -> SearchResponse:
    """
    Backward compatible search function wrapper.
    Uses fast, focused deep search.

    Args:
        query: The search query
        num_results: Number of results to fetch (capped at 5 for speed)

    Returns:
        SearchResponse with search results and completion status
    """
    return await deep_search_internet(query, max_pages=min(num_results, 5))


async def fetch_content(url: str) -> FetchResponse:
    """
    Fetch and extract content from a URL using Crawl4AI.
    Applies aggressive content cleaning to remove boilerplate.
    Validates that URL is real before fetching.

    Args:
        url: The URL to fetch (must be a real, valid URL)

    Returns:
        FetchResponse with clean content, warnings, and completion status
    """
    # Validate URL first
    if not validate_url(url):
        return FetchResponse(
            content=f"❌ Invalid or suspicious URL: {url}\n\nURLs must:\n- Start with http:// or https://\n- Have a valid domain\n- Not be made up or fabricated",
            warnings=["Invalid URL format"],
            is_complete=False,
        )

    try:
        async with AsyncWebCrawler() as crawler:
            result = await crawler.arun(url=url, config=crawler_config)

            if result and result.markdown:
                source = urlparse(url).netloc.replace("www.", "") or url
                content = result.markdown

                # Validate content quality
                is_sufficient, quality_msg = is_content_sufficient(content)

                warnings = []
                if not is_sufficient:
                    warnings.append(f"⚠️  Content quality: {quality_msg}")

                return FetchResponse(
                    content=f"**Content from {source}:**\n\n{content}\n\n[Source: {url}]",
                    warnings=warnings,
                    is_complete=is_sufficient,
                )
            else:
                return FetchResponse(
                    content=f"Could not fetch content from {url}",
                    warnings=["Failed to extract content"],
                    is_complete=False,
                )

    except Exception as e:
        return FetchResponse(
            content=f"Error fetching {url}: {str(e)}",
            warnings=[f"Fetch error: {str(e)}"],
            is_complete=False,
        )


def web_search(query: str) -> str:
    """
    Synchronous wrapper for search_internet.
    Used as a tool for Ollama chat.
    Fast, focused searching with aggressive filtering.
    Returns result with content and proper citations.

    RULES:
    - Only use URLs returned from actual search results
    - Never fabricate, guess, or make up web links
    - Always include [Source: URL] for every result
    - Never synthesize links that weren't found in searches
    """
    try:
        result: SearchResponse = asyncio.run(search_internet(query))

        # Format result as string with warnings if needed
        output = ""

        if result.warnings:
            output += "⚠️  **Search Quality Notice:**\n"
            for warning in result.warnings:
                output += f"  {warning}\n"
            output += "\n"

        if not result.is_complete:
            output += "❌ **WARNING: Search results may be incomplete.**\n"
            output += "   Some pages failed to load or had insufficient content.\n"
            output += "   Consider refining your search query for better results.\n\n"

        output += result.content

        return output
    except Exception as e:
        return f"Search error: {str(e)}"


def web_fetch(url: str) -> str:
    """
    Synchronous wrapper for fetch_content.
    Used as a tool for Ollama chat.
    Returns result with content and proper citations.

    RULES:
    - URL must be real and valid (starts with http/https)
    - Never accept made-up or fabricated URLs
    - Always cite the exact source URL
    - Reject any URL that looks suspicious or invalid
    """
    try:
        result = asyncio.run(fetch_content(url))

        # Format result as string with warnings if needed
        output = ""

        if result.warnings:
            output += "⚠️  **Content Quality Notice:**\n"
            for warning in result.warnings:
                output += f"  {warning}\n"
            output += "\n"

        if not result.is_complete:
            output += (
                "⚠️  **WARNING: Content may be incomplete or of poor quality.**\n\n"
            )

        output += result.content

        return output
    except Exception as e:
        return f"Fetch error: {str(e)}"


if __name__ == "__main__":
    # Test the search agent
    print("Testing fast search agent...")
    result = web_search("what is python programming")
    print(result)
