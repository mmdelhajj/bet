# Store Scraper - LibMemoires

A web scraping solution for extracting product information from https://store.libmemoires.com/

## Important Notice

The target website (**https://store.libmemoires.com/**) has strong anti-bot protection (likely Cloudflare or similar CDN protection) that blocks automated scraping attempts. This presents several challenges:

- Standard HTTP requests return 403 Forbidden
- The site blocks requests without proper browser signatures
- Headless browsers may also be detected and blocked

## Available Scripts

### 1. scraper_simple.py
Basic scraper using requests and BeautifulSoup.
- **Pros**: Simple, lightweight, no browser needed
- **Cons**: Likely blocked by anti-bot protection
- **Use case**: If the website removes its anti-bot protection

### 2. scraper.py
Uses Playwright with headless browser.
- **Pros**: Can execute JavaScript, better at mimicking real browsers
- **Cons**: Requires Playwright browsers to be installed, may still be blocked
- **Use case**: When you have Playwright properly set up

### 3. scraper_advanced.py
Uses Selenium with advanced techniques.
- **Pros**: Can use Chrome/Chromium with extensions
- **Cons**: Requires Chrome/Chromium browser, may need manual CAPTCHA solving
- **Use case**: When you have a Chrome browser installed

## Recommended Solutions

### Option 1: Manual Data Export
The most reliable approach given the anti-bot protection:

1. Open the website in your browser: https://store.libmemoires.com/
2. Use browser developer tools (F12)
3. Run this JavaScript in the console to extract data:

```javascript
// Extract all products on the page
const products = [];
const productElements = document.querySelectorAll('[your-product-selector]'); // Update this

productElements.forEach((el, index) => {
    const name = el.querySelector('h2, h3, [class*="title"]')?.innerText || '';
    const price = el.querySelector('[class*="price"]')?.innerText || '';
    const img = el.querySelector('img')?.src || '';
    const url = el.querySelector('a')?.href || '';

    products.push({
        id: index + 1,
        name,
        price,
        image: img,
        url
    });
});

// Download as JSON
console.log(JSON.stringify({
    scraped_at: new Date().toISOString(),
    total_items: products.length,
    source: window.location.href,
    items: products
}, null, 2));

// Or copy to clipboard
copy(JSON.stringify({
    scraped_at: new Date().toISOString(),
    total_items: products.length,
    source: window.location.href,
    items: products
}, null, 2));
```

4. Paste the output into a `store_items.json` file

### Option 2: Browser Extension
Use a browser extension for data extraction:
- **Data Miner**: https://dataminer.io/
- **Web Scraper**: https://webscraper.io/
- **Import.io**: https://www.import.io/

### Option 3: Run on Different Environment
The anti-bot protection may vary by location/IP:

1. Run the scripts on a different machine/network
2. Use a residential proxy service
3. Use a cloud service with different IPs
4. Try from a home network instead of cloud/data center

### Option 4: Contact the Website
If you need regular access to the data:
- Check if they have an API
- Contact them about data access
- Check their robots.txt and terms of service

## Installation

If you want to try the automated scripts:

```bash
# Install dependencies
pip install -r requirements.txt

# For Playwright (scraper.py)
playwright install chromium

# For Selenium (scraper_advanced.py)
# Ensure Chrome/Chromium is installed on your system
```

## Usage

Try each scraper in order of likelihood to work:

```bash
# Try the simple scraper first
python scraper_simple.py

# If that fails, try Playwright (if installed)
python scraper.py

# If that fails, try Selenium (if Chrome is available)
python scraper_advanced.py
```

## Output Format

All scrapers save data in the same JSON format:

```json
{
  "scraped_at": "2025-10-20T12:00:00",
  "total_items": 10,
  "source": "https://store.libmemoires.com/",
  "items": [
    {
      "id": 1,
      "name": "Product Name",
      "price": "$99.99",
      "image": "https://store.libmemoires.com/image.jpg",
      "image_alt": "Product description",
      "url": "https://store.libmemoires.com/product/..."
    }
  ]
}
```

## Debugging Files

When scrapers run, they may create these debugging files:

- `page_source.html` - Raw HTML of the page
- `debug_screenshot.png` - Screenshot of what the browser sees
- `page_screenshot.png` - Another screenshot file
- `store_items.json` - The final output data

## Troubleshooting

### 403 Forbidden Error
The website is blocking your request. Try:
- Using a different network/IP address
- Adding delays between requests
- Using residential proxies
- Manual extraction (see Option 1 above)

### No Products Found
The website structure may have changed. Try:
- Inspecting the page HTML manually
- Updating the CSS selectors in the scripts
- Using browser developer tools to find the correct selectors

### Browser Not Found (Selenium/Playwright)
Install the required browser:
```bash
# For Playwright
playwright install chromium

# For Selenium
# Install Chrome or Chromium on your system
apt-get install chromium-browser  # Ubuntu/Debian
```

## Legal and Ethical Considerations

- Always respect the website's `robots.txt` file
- Follow their Terms of Service
- Don't overload their servers with requests
- Consider rate limiting if you run automated scrapers
- This tool is for personal/educational use only
- Check if they provide an official API before scraping

## Project Structure

```
.
├── README.md                  # This file
├── requirements.txt           # Python dependencies
├── scraper_simple.py         # Basic scraper (requests + BeautifulSoup)
├── scraper.py                # Playwright-based scraper
├── scraper_advanced.py       # Selenium-based scraper
└── manual_extraction.md      # Guide for manual data extraction
```

## Support

If you encounter issues:
1. Check the debugging files created by the scrapers
2. Inspect the website manually to see its structure
3. Try manual extraction as described above
4. Consider contacting the website for official data access

## Next Steps

Given the anti-bot protection:

1. **Try manual extraction first** (see Option 1 above)
2. If you need automation, run on a home network/different IP
3. Consider using browser extensions for easier extraction
4. Check if the website offers an API or data export feature

---

**Created**: October 2025
**Purpose**: Extract product data from LibMemoires store
**Status**: Blocked by anti-bot protection - manual extraction recommended
