# URL and File Text Extraction Project

Extract important text from URLs (web pages and PDFs) and local files, storing results in a pandas DataFrame.

## 🚨 Important: Handling Blocked URLs (403 Errors)

Many websites block automated requests. **See [WORKAROUNDS.md](WORKAROUNDS.md)** for detailed solutions.

**Quick fix:** Manually download files and use `extract_text_simple.py` for 100% reliability.

---

## 📁 Scripts Overview

This project includes **3 scripts** for different use cases:

### 1. `extract_text_from_urls.py` - Original (Basic)
**Best for:** Public URLs without bot protection

```python
from extract_text_from_urls import extract_text_from_urls

urls = ['https://example.com/doc.pdf', 'https://example.com/page.html']
df = extract_text_from_urls(urls)
```

**Features:**
- Fast requests-based extraction
- Good for simple, public URLs
- Automatic PDF vs webpage detection

**Limitations:**
- Won't work with bot-protected sites (403 errors)
- Can't handle JavaScript-heavy pages

---

### 2. `extract_text_enhanced.py` - Advanced (Multiple Methods)
**Best for:** Mix of protected and public URLs, with fallback options

```python
from extract_text_enhanced import extract_text_from_sources

sources = [
    'https://protected-site.com/doc.pdf',  # Will try Selenium
    'downloads/local-file.pdf',             # Local file
    'https://public-site.com/page.html'     # Public URL
]

df = extract_text_from_sources(sources, use_selenium=True)
```

**Features:**
- Multiple extraction methods (requests + Selenium)
- Automatic fallback to Selenium if requests fail
- Supports both URLs and local files
- Better PDF extraction with pdfplumber

**Requirements:**
```bash
pip install selenium pdfplumber
```

---

### 3. `extract_text_simple.py` - Local Files (Most Reliable) ⭐
**Best for:** Pre-downloaded files - **RECOMMENDED for blocked sites**

```python
from extract_text_simple import process_files

files = [
    'downloads/learning-paths.pdf',
    'downloads/webpage.html',
]

df = process_files(files)
```

**Features:**
- 100% reliable (no network issues)
- Works with manually downloaded files
- Best PDF and HTML extraction
- Fast processing

**Workflow:**
1. Download files manually in your browser
2. Save to a folder (e.g., `downloads/`)
3. Run the script to extract text

---

## 🚀 Quick Start

### Installation

```bash
# Install core dependencies
pip install -r requirements.txt

# Optional: For enhanced features
pip install pdfplumber selenium webdriver-manager
```

### Method 1: Simple Local File Processing (Recommended)

```bash
# 1. Create downloads folder
mkdir downloads

# 2. Download your files manually in browser to downloads/

# 3. Run extraction
python extract_text_simple.py
```

### Method 2: Direct URL Extraction

```bash
# For public URLs without protection
python extract_text_from_urls.py
```

### Method 3: Enhanced with Selenium

```bash
# For protected sites
python extract_text_enhanced.py
```

---

## 📊 DataFrame Structure

All scripts return a pandas DataFrame with:

| Column | Description |
|--------|-------------|
| **source** / **url** | Original URL or file path |
| **type** | Content type ('PDF', 'Webpage', 'HTML', 'Text') |
| **extracted_text** | The extracted content |
| **status** | 'Success' or 'Failed' |
| **text_length** | Character count |

---

## 💡 Usage Examples

### Example 1: Process Downloaded Files

```python
from extract_text_simple import process_files
from pathlib import Path

# Get all PDFs and HTML files from downloads folder
downloads = Path('downloads')
files = list(downloads.glob('*.pdf')) + list(downloads.glob('*.html'))

# Process files
df = process_files(files)

# View results
print(df[['file_name', 'type', 'status', 'text_length']])

# Save to CSV
df.to_csv('results.csv', index=False)

# Export individual text files
for idx, row in df.iterrows():
    if row['status'] == 'Success':
        with open(f"text_{idx}.txt", 'w') as f:
            f.write(row['extracted_text'])
```

### Example 2: Mix of URLs and Files

```python
from extract_text_enhanced import extract_text_from_sources

sources = [
    # Local files you've downloaded
    'downloads/document.pdf',
    'downloads/webpage.html',

    # Public URLs (if accessible)
    'https://example.com/public-doc.pdf',
]

# Extract with Selenium fallback
df = extract_text_from_sources(sources, use_selenium=True)

# Filter successful extractions
success_df = df[df['status'] == 'Success']
print(f"Extracted {len(success_df)}/{len(df)} sources successfully")
```

### Example 3: Batch Process Directory

```python
from extract_text_simple import process_files
from pathlib import Path

def process_directory(directory_path):
    """Process all supported files in a directory."""
    path = Path(directory_path)

    # Get all supported files
    files = (
        list(path.glob('*.pdf')) +
        list(path.glob('*.html')) +
        list(path.glob('*.htm')) +
        list(path.glob('*.txt'))
    )

    print(f"Found {len(files)} files")

    # Process
    df = process_files(files)

    # Save results
    output_file = f"{directory_path}/extraction_results.csv"
    df.to_csv(output_file, index=False)

    return df

# Usage
df = process_directory('downloads')
```

### Example 4: Custom Processing with URL Mapping

```python
from extract_text_simple import process_files

# Map local files to their original URLs for reference
url_mapping = {
    'downloads/doc1.pdf': 'https://example.com/original/doc1.pdf',
    'downloads/page1.html': 'https://example.com/page/123',
}

files = list(url_mapping.keys())
df = process_files(files, url_mapping=url_mapping)

# Now DataFrame includes 'original_url' column
print(df[['file_name', 'original_url', 'status']])
```

---

## 🔧 Advanced Features

### Custom Text Extraction

```python
from extract_text_simple import extract_text_from_pdf, extract_text_from_html

# Extract from single PDF
text = extract_text_from_pdf('document.pdf')
print(f"Extracted {len(text)} characters")

# Extract from single HTML
text = extract_text_from_html('page.html')
```

### Filter and Analyze Results

```python
# Get only successful extractions
successful = df[df['status'] == 'Success']

# Find longest document
longest_idx = successful['text_length'].idxmax()
print(f"Longest document: {successful.loc[longest_idx, 'file_name']}")
print(f"Length: {successful.loc[longest_idx, 'text_length']} characters")

# Get statistics
print(successful['text_length'].describe())

# Search for keyword in extracted text
keyword = "machine learning"
matches = df[df['extracted_text'].str.contains(keyword, case=False, na=False)]
print(f"Found '{keyword}' in {len(matches)} documents")
```

---

## 📋 Supported File Types

| Type | Extensions | Library Used |
|------|-----------|--------------|
| PDF | `.pdf` | PyPDF2, pdfplumber |
| HTML | `.html`, `.htm` | BeautifulSoup4 |
| Text | `.txt` | Native Python |

---

## 🐛 Troubleshooting

### Problem: "403 Forbidden" errors

**Solution:** Use `extract_text_simple.py` with manually downloaded files.

See [WORKAROUNDS.md](WORKAROUNDS.md) for detailed solutions.

### Problem: Empty text from PDF

**Possible causes:**
- PDF contains only images (needs OCR)
- PDF is encrypted/protected

**Try:**
1. Install pdfplumber: `pip install pdfplumber`
2. Open PDF manually to verify it has selectable text
3. If scanned images, use OCR tools (tesseract)

### Problem: Missing content from HTML

**Possible causes:**
- JavaScript-loaded content (not saved)
- Incomplete download

**Solution:**
- Save page as "Complete" in browser (Ctrl+S)
- Use browser extension like "SingleFile"
- Use Selenium to wait for content

### Problem: Selenium not working

**Check:**
```bash
# Install Chrome/Chromium
# Then install driver manager
pip install webdriver-manager

# Or download ChromeDriver manually
# https://chromedriver.chromium.org/
```

---

## 📖 Additional Resources

- **Example Notebook:** `example_usage.ipynb` - Interactive examples
- **Workarounds Guide:** `WORKAROUNDS.md` - Detailed solutions for blocked sites
- **Requirements:** `requirements.txt` - All dependencies

---

## 🎯 Recommended Workflow

For most reliable results with any URLs:

```bash
# Step 1: Create project structure
mkdir downloads
cd downloads

# Step 2: Manually download files in browser
# - Right-click PDF links → "Save as"
# - Ctrl+S on web pages → "Webpage, Complete"

# Step 3: Process all downloaded files
cd ..
python extract_text_simple.py

# Step 4: Analyze results
# Check extracted_text_results.csv
```

---

## ⚠️ Important Notes

- **Rate Limiting:** Add delays between requests to avoid being blocked
- **Terms of Service:** Respect website ToS and robots.txt
- **Personal Use:** These scripts are for personal/educational use
- **Large Files:** Very large PDFs may take time to process
- **Encoding:** Script handles UTF-8 and attempts to handle other encodings

---

## 📞 Need Help?

**Common Issues:**
1. **403 Errors** → Use manual download method
2. **Empty Text** → Check if PDF has selectable text
3. **Slow Processing** → Process files locally instead of URLs
4. **Import Errors** → Install missing packages: `pip install -r requirements.txt`

**Check:**
- File exists and is not corrupted
- File has extractable content (not just images)
- Correct file permissions
- Sufficient disk space for CSV output

---

## 📄 License

Free to use for personal and educational purposes.

---

## 🎉 Quick Command Reference

```bash
# Install dependencies
pip install -r requirements.txt

# Basic extraction (public URLs)
python extract_text_from_urls.py

# Local file processing (recommended)
python extract_text_simple.py

# Enhanced with Selenium
python extract_text_enhanced.py

# View results
cat extracted_text_results.csv

# Process specific directory
python -c "from extract_text_simple import process_directory; process_directory('downloads')"
```

---

**For your ServiceNow URLs specifically:** They have bot protection. Download them manually, save to `downloads/`, then run `extract_text_simple.py`. This gives you 100% reliability!
