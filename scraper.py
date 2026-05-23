import os
import re
import asyncio
from playwright.async_api import async_playwright

TOPICS = {
    "01. Topic One": {
        "01. Introduction": "https://www.geeksforgeeks.org/...",
        "02. Article 2": "https://www.geeksforgeeks.org/...",
    },
    "02. Topic Two": {
        "01. Article 1": "https://www.geeksforgeeks.org/...",
    }
}

OUTPUT_DIR = "output"

def sanitize_filename(name):
    """Make the string safe for use as a filename."""
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    name = name.replace(" ", "_")
    return name

async def save_pdf(context, url, output_path, sem, retries=3):
    """Load a URL and save it as a PDF with retry mechanism."""
    async with sem:
        for attempt in range(retries):
            page = await context.new_page()
            try:
                print(f"  -> Loading {url} (Attempt {attempt + 1})...")
                
                # Block trackers, and unneeded media to speed up network
                async def route_intercept(route):
                    req_type = route.request.resource_type
                    url_lower = route.request.url.lower()
                    if req_type in ["media", "font"] or "doubleclick" in url_lower or "google-analytics" in url_lower or "googlesyndication" in url_lower:
                        await route.abort()
                    else:
                        await route.continue_()
                
                await page.route("**/*", route_intercept)
                
                # Wait only for DOM, not networkidle
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                # Scroll to bottom quickly to trigger lazy-loaded images
                await page.evaluate("""
                    async () => {
                        await new Promise((resolve) => {
                            let totalHeight = 0;
                            const distance = 400;
                            const timer = setInterval(() => {
                                const scrollHeight = document.body.scrollHeight;
                                window.scrollBy(0, distance);
                                totalHeight += distance;
                                if(totalHeight >= scrollHeight - window.innerHeight || totalHeight > 15000) {
                                    clearInterval(timer);
                                    resolve();
                                }
                            }, 50);
                        });
                    }
                """)
                
                # Force data-src to src just in case
                await page.evaluate("""
                    () => {
                        document.querySelectorAll('img').forEach(img => {
                            if (img.dataset.src && img.src !== img.dataset.src) {
                                img.src = img.dataset.src;
                            }
                        });
                    }
                """)
                
                # Wait for all images to actually load, up to 10 seconds
                try:
                    await page.wait_for_function("""
                        () => {
                            const images = Array.from(document.querySelectorAll('img'));
                            return images.every(img => img.complete);
                        }
                    """, timeout=10000)
                except:
                    pass
                
                # Wait briefly for any remaining paints
                await asyncio.sleep(1)
                
                # Print to PDF
                await page.pdf(
                    path=output_path,
                    format="A4",
                    print_background=True,
                    margin={"top": "1cm", "bottom": "1cm", "left": "1cm", "right": "1cm"}
                )
                print(f"  -> Successfully saved: {output_path}")
                await page.close()
                return True
            except Exception as e:
                print(f"  -> Error saving {url}: {e}")
                try:
                    await page.close()
                except:
                    pass
                if attempt < retries - 1:
                    print("  -> Retrying...")
                    await asyncio.sleep(1)
                else:
                    print(f"  -> Failed to save {url} after {retries} attempts.")
                    return False

async def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    visited_links = set()
    sem = asyncio.Semaphore(5) # Run 5 tabs concurrently

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1920, "height": 1080})

        tasks = []
        for topic_name, articles in TOPICS.items():
            safe_topic_name = sanitize_filename(topic_name)
            topic_dir = os.path.join(OUTPUT_DIR, safe_topic_name)
            os.makedirs(topic_dir, exist_ok=True)
            print(f"\nQueueing Topic: {topic_name}")

            for article_name, url in articles.items():
                if url in visited_links:
                    continue
                
                safe_article_name = sanitize_filename(article_name) + ".pdf"
                output_path = os.path.join(topic_dir, safe_article_name)
                
                if os.path.exists(output_path):
                    visited_links.add(url)
                    continue

                visited_links.add(url)
                tasks.append(save_pdf(context, url, output_path, sem))
        
        # Execute all tasks concurrently (up to semaphore limit)
        if tasks:
            print(f"\nStarting {len(tasks)} concurrent downloads...")
            await asyncio.gather(*tasks)
                    
        await browser.close()
        print("\nAll tasks completed!")

if __name__ == "__main__":
    asyncio.run(main())
