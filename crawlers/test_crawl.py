from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, CacheMode
import asyncio
import os
current_dir = os.path.dirname(os.path.abspath(__file__))

async def crawl():
    async with AsyncWebCrawler() as crawler:
        page = await crawler.arun(
            url="https://www.reddit.com/r/ollama/comments/1dcbivu/what_is_the_best_llm_to_run_function_calling_in/",
            config=CrawlerRunConfig(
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
            ),
        )
        print()
        with open(os.path.join(current_dir, "crawl_output.md"), "w", encoding="utf-8") as f:
            f.write(page.markdown)


if __name__ == "__main__":
    asyncio.run(crawl())
