# Manual Data Extraction Guide

Since https://store.libmemoires.com/ has anti-bot protection, here's a detailed guide for manually extracting the data.

## Method 1: Browser Console JavaScript

### Step 1: Open the Website
1. Open https://store.libmemoires.com/ in your browser
2. Let the page fully load with all products visible
3. If the site has "Load More" or pagination, scroll/click to load all products

### Step 2: Open Developer Console
- **Chrome/Edge**: Press `F12` or `Ctrl+Shift+J` (Windows) / `Cmd+Option+J` (Mac)
- **Firefox**: Press `F12` or `Ctrl+Shift+K` (Windows) / `Cmd+Option+K` (Mac)
- **Safari**: Enable Developer menu in Preferences, then `Cmd+Option+C`

### Step 3: Inspect a Product
1. Right-click on a product and select "Inspect"
2. Find the parent element that contains the whole product
3. Note the CSS class or selector (e.g., `.product`, `.item`, `article`)

### Step 4: Run Extraction Script

Modify and paste this script in the console:

```javascript
// STEP 1: Update this selector based on what you found in Step 3
const PRODUCT_SELECTOR = '.product'; // Change this!
const NAME_SELECTOR = 'h2, h3, .title, .product-title';
const PRICE_SELECTOR = '.price, [class*="price"]';
const IMAGE_SELECTOR = 'img';
const LINK_SELECTOR = 'a';

// STEP 2: Extract data
function extractProducts() {
    const products = [];
    const productElements = document.querySelectorAll(PRODUCT_SELECTOR);

    console.log(`Found ${productElements.length} products`);

    productElements.forEach((el, index) => {
        try {
            // Extract name
            const nameEl = el.querySelector(NAME_SELECTOR);
            const name = nameEl ? nameEl.innerText.trim() : '';

            // Extract price
            const priceEl = el.querySelector(PRICE_SELECTOR);
            const price = priceEl ? priceEl.innerText.trim() : '';

            // Extract image
            const imgEl = el.querySelector(IMAGE_SELECTOR);
            let image = imgEl ? (imgEl.src || imgEl.dataset.src) : '';

            // Extract alt text
            const imageAlt = imgEl ? imgEl.alt : '';

            // Extract URL
            const linkEl = el.querySelector(LINK_SELECTOR);
            const url = linkEl ? linkEl.href : '';

            // Add to products array
            products.push({
                id: index + 1,
                name,
                price,
                image,
                image_alt: imageAlt,
                url
            });

        } catch (error) {
            console.error(`Error processing product ${index}:`, error);
        }
    });

    return products;
}

// STEP 3: Run extraction
const products = extractProducts();

// STEP 4: Create output
const output = {
    scraped_at: new Date().toISOString(),
    total_items: products.length,
    source: window.location.href,
    items: products
};

// STEP 5: Show results
console.log('='.repeat(60));
console.log('EXTRACTION COMPLETE');
console.log('='.repeat(60));
console.log(`Total items: ${products.length}`);
console.log('\nFirst item:', products[0]);
console.log('\nFull JSON output (copy from below):');
console.log(JSON.stringify(output, null, 2));

// STEP 6: Copy to clipboard (may not work in all browsers)
try {
    copy(JSON.stringify(output, null, 2));
    console.log('\n✓ Data copied to clipboard!');
} catch (e) {
    console.log('\nTo copy: Right-click the output above and select "Copy object"');
}

// Return the data
output;
```

### Step 5: Save the Data
1. The JSON output will be displayed in the console
2. It's also copied to your clipboard (in most browsers)
3. Paste it into a new file called `store_items.json`

## Method 2: Browser Extension

### Using Web Scraper Extension (Chrome)

1. **Install the Extension**
   - Go to: https://chrome.google.com/webstore
   - Search for "Web Scraper - Free Web Scraping"
   - Install it

2. **Create a Sitemap**
   - Open Web Scraper from Chrome DevTools
   - Create a new sitemap
   - Set start URL to: https://store.libmemoires.com/

3. **Add Selectors**
   - Click "Add new selector"
   - Name: "product", Type: "Element", Selector: [find the product class]
   - Multiple: yes

   Then add child selectors:
   - Name: "name", Type: "Text", Selector: [name selector]
   - Name: "price", Type: "Text", Selector: [price selector]
   - Name: "image", Type: "Image", Selector: [img selector]

4. **Scrape**
   - Click "Scrape"
   - Wait for completion
   - Export as JSON or CSV

### Using Data Miner Extension

1. **Install**: https://dataminer.io/
2. **Open the page**: https://store.libmemoires.com/
3. **Click the Data Miner extension**
4. **Record a recipe** or use a pre-made one
5. **Extract and download**

## Method 3: cURL + Manual Parsing

If the anti-bot protection isn't too strict:

```bash
# Download the page
curl "https://store.libmemoires.com/" \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  -H "Accept: text/html,application/xhtml+xml" \
  -H "Accept-Language: en-US,en;q=0.9" \
  -o page.html

# Then open page.html and extract data manually or with the scripts
```

## Method 4: Use a Proxy

If you have access to a proxy service:

1. Get a residential proxy (not datacenter)
2. Configure your browser to use the proxy
3. Then use Method 1 or 2 above
4. Or configure the Python scrapers to use the proxy

## Method 5: Network Tab Export

1. Open DevTools (F12)
2. Go to Network tab
3. Reload the page
4. Look for API calls that return product data (JSON)
5. Right-click and "Copy response"
6. Parse the JSON

## Troubleshooting

### Can't Find Product Selector
1. Right-click on a product → Inspect
2. Look at the HTML structure
3. Common patterns:
   - `<div class="product">`
   - `<article class="item">`
   - `<li class="product-item">`
   - Look for repeated elements

### Script Doesn't Work
1. Check browser console for errors
2. Make sure you updated the PRODUCT_SELECTOR
3. Try different selectors:
   ```javascript
   // Try these one at a time
   const PRODUCT_SELECTOR = '.product';
   const PRODUCT_SELECTOR = '.item';
   const PRODUCT_SELECTOR = 'article';
   const PRODUCT_SELECTOR = '[data-product]';
   ```

### No Data Extracted
1. The page might be using dynamic loading
2. Scroll to the bottom to load all products
3. Wait for all images to load
4. Then run the script

## Converting to Other Formats

### JSON to CSV (using Python)

```python
import json
import csv

with open('store_items.json', 'r') as f:
    data = json.load(f)

with open('store_items.csv', 'w', newline='', encoding='utf-8') as f:
    if data['items']:
        writer = csv.DictWriter(f, fieldnames=data['items'][0].keys())
        writer.writeheader()
        writer.writerows(data['items'])
```

### JSON to Excel

Use an online converter or:
1. Open Excel
2. Data → From Text/CSV → Select the JSON file
3. Or import the CSV created above

## Tips

- **Take your time**: Manual extraction is reliable
- **Save often**: Save your progress
- **Check the data**: Review a few items to ensure accuracy
- **Multiple pages**: If the site has pagination, extract each page
- **Images**: Consider if you need to download the actual images or just URLs

## Questions?

1. First, inspect the page structure
2. Try the JavaScript method - it's most flexible
3. If stuck, consider using a browser extension
4. For large sites, consider contacting the owner for data access

---

Good luck with your data extraction!
