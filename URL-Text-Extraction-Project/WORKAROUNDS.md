# Workarounds for Blocked URLs (403 Errors)

Many websites block automated requests to prevent scraping. Here are several workarounds to extract text from protected URLs.

## Problem

When you try to access certain URLs programmatically, you may encounter:
- **403 Forbidden** - Server blocking automated requests
- **Cloudflare/Bot Detection** - Advanced protection systems
- **JavaScript-heavy sites** - Content loaded dynamically

## Solutions

### ⭐ Solution 1: Manual Download + Local Processing (RECOMMENDED)

This is the **most reliable** method and works for all sites.

#### Steps:
1. **Manually download the files** in your browser:
   - For PDFs: Right-click → "Save as"
   - For web pages: Ctrl+S (Save page)

2. **Organize your downloads**:
   ```bash
   mkdir downloads
   # Move your downloaded files here
   ```

3. **Use the simple extraction script**:
   ```python
   python extract_text_simple.py
   ```

#### Example:
```python
from extract_text_simple import process_files

# Process your downloaded files
file_paths = [
    'downloads/learning-paths.pdf',
    'downloads/sb-itsm.html',
]

df = process_files(file_paths)
print(df[['file_name', 'status', 'text_length']])
```

**Advantages:**
- ✅ Works 100% of the time
- ✅ No bot detection issues
- ✅ Faster processing (no network delays)
- ✅ Can save files for future reference

---

### Solution 2: Use Selenium (Browser Automation)

Selenium controls a real browser, which can bypass many bot protections.

#### Setup:
```bash
pip install selenium webdriver-manager
```

#### Usage:
```python
from extract_text_enhanced import extract_text_from_sources

urls = ['https://example.com/page.html']
df = extract_text_from_sources(urls, use_selenium=True)
```

**Advantages:**
- ✅ Bypasses most bot detection
- ✅ Handles JavaScript-heavy sites
- ✅ Can interact with dynamic content

**Disadvantages:**
- ❌ Slower than requests
- ❌ Requires Chrome/Firefox installed
- ❌ Higher resource usage

---

### Solution 3: Use Browser Extensions

Use browser extensions to save complete web pages including all content.

#### Recommended Extensions:
- **SingleFile** (Chrome/Firefox) - Saves complete page as single HTML
- **Save Page WE** - Advanced page saving
- **Web Scraper** - Structured data extraction

#### Steps:
1. Install extension
2. Navigate to the page
3. Use extension to save complete page
4. Process with `extract_text_simple.py`

---

### Solution 4: Use APIs (If Available)

Some websites offer official APIs for content access.

#### Check for:
- REST APIs
- GraphQL endpoints
- RSS/Atom feeds
- Official documentation

#### Example:
```python
# If ServiceNow has an API:
import requests

api_key = "your_api_key"
headers = {"Authorization": f"Bearer {api_key}"}
response = requests.get("https://api.servicenow.com/...", headers=headers)
```

---

### Solution 5: Better PDF Extraction

For PDFs specifically, use `pdfplumber` for better text extraction.

#### Install:
```bash
pip install pdfplumber
```

#### Usage:
```python
import pdfplumber

with pdfplumber.open('document.pdf') as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        print(text)
```

**Better for:**
- ✅ Tables in PDFs
- ✅ Text with complex layouts
- ✅ Scanned documents (with OCR)

---

### Solution 6: Use Proxy/VPN

Some sites block based on IP address or geographic location.

#### Options:
- Free proxies (unreliable)
- Paid proxy services
- VPN services

#### Usage:
```python
import requests

proxies = {
    'http': 'http://proxy.example.com:8080',
    'https': 'http://proxy.example.com:8080',
}

response = requests.get(url, proxies=proxies)
```

---

### Solution 7: Request Delays & Rate Limiting

Add delays between requests to avoid triggering rate limits.

```python
import time

for url in urls:
    result = extract_text(url)
    time.sleep(5)  # Wait 5 seconds between requests
```

---

## Quick Comparison

| Method | Reliability | Speed | Complexity | Cost |
|--------|-------------|-------|------------|------|
| **Manual Download** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐ | Free |
| **Selenium** | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | Free |
| **Browser Extensions** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ | Free |
| **APIs** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | Varies |
| **Proxy/VPN** | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | Paid |

---

## Recommended Workflow for Your URLs

For the ServiceNow URLs you provided:

### Step 1: Manual Download
```bash
# Create downloads folder
mkdir downloads
cd downloads
```

### Step 2: Download in Browser
1. Open https://www.servicenow.com/content/dam/servicenow-assets/public/en-us/doc-type/infographic/learning-paths.pdf
2. Save as: `learning-paths.pdf`
3. Open https://www.servicenow.com/standard/resource-center/solution-brief/sb-itsm.html
4. Save as: `sb-itsm.html` (Ctrl+S → "Webpage, Complete")

### Step 3: Process Files
```python
from extract_text_simple import process_files
from pathlib import Path

# Get all files from downloads folder
downloads = Path('downloads')
files = list(downloads.glob('*.pdf')) + list(downloads.glob('*.html'))

# Process and extract
df = process_files(files)

# Save results
df.to_csv('extracted_results.csv', index=False)

# View extracted text
for idx, row in df.iterrows():
    print(f"\n{'='*60}")
    print(f"File: {row['file_name']}")
    print(f"Status: {row['status']}")
    print(f"\nExtracted Text:\n{row['extracted_text'][:1000]}...")
```

---

## Troubleshooting

### Issue: "403 Forbidden" Error
**Solution:** Use manual download or Selenium

### Issue: Empty text from PDF
**Try:**
1. Install pdfplumber: `pip install pdfplumber`
2. PDF might be scanned images (needs OCR)
3. Try opening PDF manually to verify it has extractable text

### Issue: HTML file has no content
**Causes:**
- JavaScript-loaded content (not saved)
- Incomplete download

**Solution:**
- Use "Save page as → Complete" in browser
- Use SingleFile extension
- Use Selenium to wait for content to load

### Issue: Selenium not working
**Check:**
```bash
# Install Chrome driver
pip install webdriver-manager

# Or manually install ChromeDriver
# Download from: https://chromedriver.chromium.org/
```

---

## Complete Example

```python
# Process a mix of online and offline sources
from extract_text_enhanced import extract_text_from_sources
from pathlib import Path

# Mix of URLs and local files
sources = [
    # Local files (downloaded manually)
    'downloads/learning-paths.pdf',
    'downloads/sb-itsm.html',

    # Online sources that might work
    'https://example.com/public-document.pdf',
]

# Extract with all methods
df = extract_text_from_sources(sources, use_selenium=True)

# Filter successful extractions
success_df = df[df['status'] == 'Success']

print(f"Successfully extracted {len(success_df)}/{len(df)} sources")
print(success_df[['source', 'type', 'text_length']])
```

---

## Need Help?

If you're still having issues:

1. **Check the file type**: Some PDFs are actually images
2. **Verify download**: Open files manually to confirm they're valid
3. **Check file size**: Empty/corrupted files won't extract
4. **Try different browser**: Some sites work better with specific browsers
5. **Check robots.txt**: `https://website.com/robots.txt` shows what's allowed

---

## Additional Resources

- **Beautiful Soup Docs**: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **Selenium Docs**: https://www.selenium.dev/documentation/
- **PDFPlumber Docs**: https://github.com/jsvine/pdfplumber
- **Requests Best Practices**: https://requests.readthedocs.io/
