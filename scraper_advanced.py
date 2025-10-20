#!/usr/bin/env python3
"""
Advanced web scraper for https://store.libmemoires.com/
Uses undetected-chromedriver to bypass anti-bot protection.
Extracts product names, images, and prices from the store.
"""

import json
import time
from datetime import datetime
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup


def scrape_store_with_selenium():
    """
    Scrape all items from the store website using undetected chromedriver.
    Returns a list of dictionaries containing item data.
    """
    url = "https://store.libmemoires.com/"
    items = []

    print(f"Starting advanced scraper for {url}")
    print("Initializing undetected Chrome driver...")

    # Set up undetected chromedriver options
    options = uc.ChromeOptions()
    options.add_argument('--headless=new')  # Run in headless mode
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')

    driver = None

    try:
        # Initialize the driver
        driver = uc.Chrome(options=options, version_main=None)

        print("Navigating to the store...")
        driver.get(url)

        # Wait for page to load
        print("Waiting for page to load...")
        time.sleep(5)  # Give extra time for anti-bot checks

        # Take a screenshot for debugging
        driver.save_screenshot('page_screenshot.png')
        print("Screenshot saved to page_screenshot.png")

        # Get page source
        page_source = driver.page_source

        # Save page source for debugging
        with open('page_source.html', 'w', encoding='utf-8') as f:
            f.write(page_source)
        print("Page source saved to page_source.html")

        # Check if we got blocked
        if 'Access denied' in page_source or 'access denied' in page_source.lower():
            print("\nStill getting access denied. The website has very strong anti-bot protection.")
            print("You may need to:")
            print("1. Run the scraper on a different machine/network")
            print("2. Use a residential proxy service")
            print("3. Manually export the data from the website")
            return items

        # Parse with BeautifulSoup
        soup = BeautifulSoup(page_source, 'html.parser')

        print(f"\nPage title: {soup.title.string if soup.title else 'No title'}")

        # Try to find products using multiple selectors
        selectors_to_try = [
            '.product',
            '.product-item',
            '.product-card',
            '[class*="product"]',
            '.item',
            '.grid-item',
            'article',
            '[data-product]',
            'li[class*="product"]',
            'div[class*="card"]',
            '.product-grid-item',
            '.grid__item',
        ]

        products = []
        product_selector = None

        for selector in selectors_to_try:
            try:
                elements = driver.find_elements(By.CSS_SELECTOR, selector)
                if len(elements) > 0:
                    print(f"Found {len(elements)} products using selector: {selector}")
                    products = elements
                    product_selector = selector
                    break
            except Exception as e:
                continue

        if not products:
            print("\nNo products found with standard selectors.")
            print("\nSearching page for product indicators...")

            # Print page structure for debugging
            body_text = soup.get_text()[:500]
            print(f"\nPage text preview:\n{body_text}")

            # Try to find any images that might be products
            all_images = driver.find_elements(By.TAG_NAME, 'img')
            print(f"\nFound {len(all_images)} images on the page")

            if len(all_images) > 0:
                print("First few image sources:")
                for img in all_images[:5]:
                    try:
                        src = img.get_attribute('src')
                        alt = img.get_attribute('alt')
                        print(f"  - {src[:80] if src else 'No src'} | Alt: {alt[:50] if alt else 'No alt'}")
                    except:
                        pass

            return items

        print(f"\nProcessing {len(products)} items...")

        for idx, product in enumerate(products, 1):
            try:
                item_data = {}

                # Extract name
                try:
                    name_elem = product.find_element(By.CSS_SELECTOR, 'h2, h3, h4, [class*="title"], [class*="name"], a[href*="product"]')
                    item_data['name'] = name_elem.text.strip()
                except:
                    pass

                # Extract price
                try:
                    price_elem = product.find_element(By.CSS_SELECTOR, '[class*="price"], [class*="cost"], [data-price]')
                    item_data['price'] = price_elem.text.strip()
                except:
                    pass

                # Extract image
                try:
                    img_elem = product.find_element(By.TAG_NAME, 'img')
                    img_src = img_elem.get_attribute('src') or img_elem.get_attribute('data-src')

                    if img_src:
                        if img_src.startswith('//'):
                            img_src = 'https:' + img_src
                        elif img_src.startswith('/'):
                            img_src = 'https://store.libmemoires.com' + img_src

                        item_data['image'] = img_src

                        alt_text = img_elem.get_attribute('alt')
                        if alt_text:
                            item_data['image_alt'] = alt_text
                except:
                    pass

                # Extract URL
                try:
                    link_elem = product.find_element(By.TAG_NAME, 'a')
                    href = link_elem.get_attribute('href')
                    if href:
                        item_data['url'] = href
                except:
                    pass

                # Only add if we have useful data
                if item_data.get('name') or item_data.get('image'):
                    item_data['id'] = idx
                    items.append(item_data)
                    print(f"  [{idx}/{len(products)}] {item_data.get('name', 'No name')[:50]}")

            except Exception as e:
                print(f"  Error processing item {idx}: {str(e)}")
                continue

        print(f"\nSuccessfully scraped {len(items)} items")

    except Exception as e:
        print(f"Error during scraping: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        if driver:
            driver.quit()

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
    print("=" * 70)
    print("Advanced Store Scraper - https://store.libmemoires.com/")
    print("Using undetected-chromedriver to bypass anti-bot protection")
    print("=" * 70)
    print()

    # Scrape the store
    items = scrape_store_with_selenium()

    if items:
        # Save to JSON
        save_to_json(items)

        # Print summary
        print("\n" + "=" * 70)
        print("SUMMARY")
        print("=" * 70)
        print(f"Total items scraped: {len(items)}")
        print(f"\nFirst 3 items:")
        for i, item in enumerate(items[:3], 1):
            print(f"\n{i}. {json.dumps(item, indent=2)}")

        print(f"\nFull data saved to store_items.json")
    else:
        print("\nNo items were scraped.")
        print("Check page_screenshot.png and page_source.html for debugging.")


if __name__ == "__main__":
    main()
