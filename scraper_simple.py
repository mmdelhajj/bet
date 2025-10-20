#!/usr/bin/env python3
"""
Web scraper for https://store.libmemoires.com/
Extracts product names, images, and prices from the store.
Uses requests and BeautifulSoup for simpler scraping.
"""

import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time


def scrape_store():
    """
    Scrape all items from the store website.
    Returns a list of dictionaries containing item data.
    """
    url = "https://store.libmemoires.com/"
    items = []

    print(f"Starting scraper for {url}")

    # Set up headers to mimic a real browser
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0',
    }

    session = requests.Session()
    session.headers.update(headers)

    try:
        print("Loading the website...")
        response = session.get(url, timeout=30)
        response.raise_for_status()

        print(f"Status Code: {response.status_code}")
        print(f"Content Length: {len(response.content)} bytes")

        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        # Save HTML for debugging
        with open('page_source.html', 'w', encoding='utf-8') as f:
            f.write(soup.prettify())
        print("Saved page source to page_source.html for debugging")

        # Try multiple selectors to find products
        selectors_to_try = [
            {'selector': '.product', 'name': 'product class'},
            {'selector': '.product-item', 'name': 'product-item class'},
            {'selector': '.product-card', 'name': 'product-card class'},
            {'selector': '[class*="product"]', 'name': 'any class containing product'},
            {'selector': '.item', 'name': 'item class'},
            {'selector': '[data-product]', 'name': 'data-product attribute'},
            {'selector': 'article', 'name': 'article tag'},
            {'selector': '.grid-item', 'name': 'grid-item class'},
            {'selector': 'li[class*="product"]', 'name': 'list items with product in class'},
            {'selector': 'div[class*="card"]', 'name': 'divs with card in class'},
        ]

        products = []
        product_selector = None

        for selector_info in selectors_to_try:
            selector = selector_info['selector']
            elements = soup.select(selector)
            if len(elements) > 0:
                print(f"Found {len(elements)} elements using selector: {selector} ({selector_info['name']})")
                products = elements
                product_selector = selector
                break

        if not products:
            print("\nCould not find products with standard selectors.")
            print("\nTrying to detect product structure from the page...")

            # Look for common e-commerce patterns
            # Check for Shopify structure
            shopify_products = soup.select('.product-grid-item, .grid__item, .product-card-wrapper')
            if shopify_products:
                print(f"Found {len(shopify_products)} Shopify-style products")
                products = shopify_products
                product_selector = 'Shopify'

            # Check for WooCommerce structure
            if not products:
                woo_products = soup.select('.product, .type-product, li.product')
                if woo_products:
                    print(f"Found {len(woo_products)} WooCommerce-style products")
                    products = woo_products
                    product_selector = 'WooCommerce'

            # Check for generic grid layouts
            if not products:
                grid_items = soup.select('[class*="grid"] > div, [class*="grid"] > li')
                if len(grid_items) > 3:  # Only if we have multiple items
                    print(f"Found {len(grid_items)} grid items")
                    products = grid_items
                    product_selector = 'Grid layout'

        if not products:
            print("\nNo products found. Analyzing page structure...")
            print("\nPage title:", soup.title.string if soup.title else "No title")
            print("\nAll unique classes on the page:")
            all_classes = set()
            for element in soup.find_all(class_=True):
                all_classes.update(element.get('class', []))
            print(", ".join(sorted(all_classes)[:50]))  # Print first 50 classes

            # Print some text content
            body_text = soup.get_text()[:1000]
            print("\nFirst 1000 characters of text:")
            print(body_text)

            return items

        print(f"\nProcessing {len(products)} items using selector: {product_selector}")

        for idx, product in enumerate(products, 1):
            try:
                item_data = {}

                # Try to extract product name
                name_element = (
                    product.find(['h2', 'h3', 'h4']) or
                    product.find(class_=lambda x: x and 'title' in x.lower()) or
                    product.find(class_=lambda x: x and 'name' in x.lower()) or
                    product.find('a', href=lambda x: x and 'product' in x)
                )

                if name_element:
                    item_data['name'] = name_element.get_text(strip=True)

                # Try to extract price
                price_element = (
                    product.find(class_=lambda x: x and 'price' in x.lower()) or
                    product.find(class_=lambda x: x and 'cost' in x.lower()) or
                    product.find('span', class_=lambda x: x and 'amount' in x.lower()) or
                    product.find(attrs={'data-price': True})
                )

                if price_element:
                    item_data['price'] = price_element.get_text(strip=True)

                # Try to extract image
                img_element = product.find('img')
                if img_element:
                    img_src = img_element.get('src') or img_element.get('data-src') or img_element.get('data-lazy-src')

                    if img_src:
                        # Convert relative URLs to absolute
                        if img_src.startswith('//'):
                            img_src = 'https:' + img_src
                        elif img_src.startswith('/'):
                            img_src = 'https://store.libmemoires.com' + img_src
                        elif not img_src.startswith('http'):
                            img_src = 'https://store.libmemoires.com/' + img_src

                        item_data['image'] = img_src

                        # Also get alt text if available
                        alt_text = img_element.get('alt')
                        if alt_text:
                            item_data['image_alt'] = alt_text

                # Try to extract product link
                link_element = product.find('a', href=True)
                if link_element:
                    href = link_element.get('href')
                    if href:
                        if href.startswith('/'):
                            href = 'https://store.libmemoires.com' + href
                        elif not href.startswith('http'):
                            href = 'https://store.libmemoires.com/' + href
                        item_data['url'] = href

                # Only add if we have at least a name or image
                if item_data.get('name') or item_data.get('image'):
                    item_data['id'] = idx
                    items.append(item_data)
                    print(f"  [{idx}/{len(products)}] Extracted: {item_data.get('name', 'No name')[:50]}")
                else:
                    # Debug: print what we found
                    if idx <= 3:  # Only for first few items
                        print(f"  [{idx}] Skipped (no name or image) - HTML: {str(product)[:200]}")

            except Exception as e:
                print(f"  Error processing item {idx}: {str(e)}")
                continue

        print(f"\nSuccessfully scraped {len(items)} items")

    except requests.exceptions.RequestException as e:
        print(f"Error fetching the website: {str(e)}")
    except Exception as e:
        print(f"Error during scraping: {str(e)}")
        import traceback
        traceback.print_exc()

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
        print(f"\nSample items (first 3):")
        for i, item in enumerate(items[:3], 1):
            print(f"\n{i}. {json.dumps(item, indent=2)}")
    else:
        print("\nNo items were scraped. Please check page_source.html for debugging.")


if __name__ == "__main__":
    main()
