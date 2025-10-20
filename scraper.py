#!/usr/bin/env python3
"""
Web scraper for https://store.libmemoires.com/
Extracts product names, images, and prices from the store.
"""

import json
import os
import time
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError


def scrape_store():
    """
    Scrape all items from the store website.
    Returns a list of dictionaries containing item data.
    """
    url = "https://store.libmemoires.com/"
    items = []

    print(f"Starting scraper for {url}")

    with sync_playwright() as p:
        # Launch browser in headless mode
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = context.new_page()

        try:
            # Navigate to the store
            print("Loading the website...")
            page.goto(url, wait_until='networkidle', timeout=60000)

            # Wait for content to load
            time.sleep(3)

            # Try to find product containers - common selectors for e-commerce sites
            selectors_to_try = [
                '.product',
                '.product-item',
                '.product-card',
                '[class*="product"]',
                '.item',
                '[data-product]',
                'article',
                '.grid-item',
                '[class*="grid"] [class*="item"]'
            ]

            product_selector = None
            for selector in selectors_to_try:
                try:
                    count = page.locator(selector).count()
                    if count > 0:
                        print(f"Found {count} products using selector: {selector}")
                        product_selector = selector
                        break
                except:
                    continue

            if not product_selector:
                # Take a screenshot for debugging
                page.screenshot(path='debug_screenshot.png')
                print("Could not find products. Screenshot saved as debug_screenshot.png")
                print("\nPage content preview:")
                print(page.content()[:2000])

                # Try to extract any visible text that might indicate products
                body_text = page.inner_text('body')
                print("\nVisible text preview:")
                print(body_text[:1000])

                browser.close()
                return items

            # Get all product elements
            products = page.locator(product_selector).all()
            print(f"Processing {len(products)} items...")

            for idx, product in enumerate(products, 1):
                try:
                    item_data = {}

                    # Try to extract product name
                    name_selectors = [
                        'h2', 'h3', 'h4', '.title', '.product-title',
                        '.product-name', '[class*="title"]', '[class*="name"]',
                        'a[href*="product"]'
                    ]

                    for name_sel in name_selectors:
                        try:
                            name_elem = product.locator(name_sel).first
                            if name_elem.count() > 0:
                                item_data['name'] = name_elem.inner_text().strip()
                                break
                        except:
                            continue

                    # Try to extract price
                    price_selectors = [
                        '.price', '[class*="price"]', '.cost',
                        '[class*="cost"]', 'span[class*="amount"]',
                        '[data-price]'
                    ]

                    for price_sel in price_selectors:
                        try:
                            price_elem = product.locator(price_sel).first
                            if price_elem.count() > 0:
                                item_data['price'] = price_elem.inner_text().strip()
                                break
                        except:
                            continue

                    # Try to extract image
                    try:
                        img = product.locator('img').first
                        if img.count() > 0:
                            img_src = img.get_attribute('src')
                            if not img_src:
                                img_src = img.get_attribute('data-src')

                            # Convert relative URLs to absolute
                            if img_src:
                                if img_src.startswith('//'):
                                    img_src = 'https:' + img_src
                                elif img_src.startswith('/'):
                                    img_src = 'https://store.libmemoires.com' + img_src

                                item_data['image'] = img_src

                                # Also get alt text if available
                                alt_text = img.get_attribute('alt')
                                if alt_text:
                                    item_data['image_alt'] = alt_text
                    except:
                        pass

                    # Try to extract product link
                    try:
                        link = product.locator('a').first
                        if link.count() > 0:
                            href = link.get_attribute('href')
                            if href:
                                if href.startswith('/'):
                                    href = 'https://store.libmemoires.com' + href
                                item_data['url'] = href
                    except:
                        pass

                    # Only add if we have at least a name or image
                    if item_data.get('name') or item_data.get('image'):
                        item_data['id'] = idx
                        items.append(item_data)
                        print(f"  [{idx}/{len(products)}] Extracted: {item_data.get('name', 'No name')[:50]}")

                except Exception as e:
                    print(f"  Error processing item {idx}: {str(e)}")
                    continue

            print(f"\nSuccessfully scraped {len(items)} items")

        except PlaywrightTimeoutError:
            print("Timeout error: The page took too long to load")
        except Exception as e:
            print(f"Error during scraping: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            browser.close()

    return items


def save_to_json(items, filename='store_items.json'):
    """
    Save scraped items to a JSON file.
    """
    data = {
        'scraped_at': datetime.now().isoformat(),
        'total_items': len(items),
        'source': 'https://store.libmemoires.com/',
        'items': items
    }

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"\nData saved to {filename}")
    return filename


def main():
    """Main execution function"""
    print("=" * 60)
    print("Store Scraper - https://store.libmemoires.com/")
    print("=" * 60)
    print()

    # Scrape the store
    items = scrape_store()

    if items:
        # Save to JSON
        save_to_json(items)

        # Print summary
        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"Total items scraped: {len(items)}")
        print(f"\nSample item:")
        if items:
            print(json.dumps(items[0], indent=2))
    else:
        print("\nNo items were scraped. Please check the website manually.")
        print("A debug screenshot may have been saved if the page loaded.")


if __name__ == "__main__":
    main()
