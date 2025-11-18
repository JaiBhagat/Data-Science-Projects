"""
Enhanced URL Text Extraction Script with Multiple Methods
Supports:
1. Requests-based extraction (fast, works for simple sites)
2. Selenium-based extraction (slower, works for protected sites)
3. Local file processing (for pre-downloaded files)
"""

import requests
import pandas as pd
from io import BytesIO
import re
from bs4 import BeautifulSoup
import PyPDF2
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Optional Selenium imports (will try to use if available)
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print("Note: Selenium not available. Install with: pip install selenium")

# Try alternative PDF library
try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False


def get_session():
    """Create a requests session with retry logic and comprehensive headers."""
    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD", "GET", "OPTIONS"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'DNT': '1',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Cache-Control': 'max-age=0',
    })

    return session


def get_selenium_driver():
    """Create a Selenium WebDriver with headless Chrome."""
    if not SELENIUM_AVAILABLE:
        return None

    try:
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

        driver = webdriver.Chrome(options=chrome_options)
        return driver
    except Exception as e:
        print(f"Warning: Could not initialize Selenium driver: {e}")
        return None


def extract_text_from_pdf_file(file_path):
    """
    Extract text from a local PDF file.

    Parameters:
    -----------
    file_path : str
        Path to the local PDF file

    Returns:
    --------
    str
        Extracted text from the PDF
    """
    try:
        # Try pdfplumber first (better extraction)
        if PDFPLUMBER_AVAILABLE:
            with pdfplumber.open(file_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
                return clean_text(text)

        # Fall back to PyPDF2
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n"
            return clean_text(text)

    except Exception as e:
        return f"Error extracting PDF from file: {str(e)}"


def extract_text_from_pdf_url(pdf_url, session=None, use_selenium=False):
    """
    Extract text from a PDF URL.

    Parameters:
    -----------
    pdf_url : str
        The URL of the PDF file
    session : requests.Session, optional
        Session object with configured headers
    use_selenium : bool
        Whether to use Selenium for downloading

    Returns:
    --------
    str
        Extracted text from the PDF
    """
    try:
        # Add https:// if not present
        if not pdf_url.startswith(('http://', 'https://')):
            pdf_url = 'https://' + pdf_url

        # Method 1: Try with requests first (fast)
        if not use_selenium:
            if session is None:
                session = get_session()

            time.sleep(1)
            response = session.get(pdf_url, timeout=30)

            if response.status_code == 200:
                pdf_file = BytesIO(response.content)

                # Try pdfplumber first
                if PDFPLUMBER_AVAILABLE:
                    try:
                        with pdfplumber.open(pdf_file) as pdf:
                            text = ""
                            for page in pdf.pages:
                                text += page.extract_text() + "\n"
                            return clean_text(text)
                    except:
                        pdf_file.seek(0)  # Reset for PyPDF2

                # Fall back to PyPDF2
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                text = ""
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
                return clean_text(text)
            else:
                response.raise_for_status()

        # Method 2: Try with Selenium if requests failed
        if use_selenium and SELENIUM_AVAILABLE:
            driver = get_selenium_driver()
            if driver:
                try:
                    driver.get(pdf_url)
                    time.sleep(3)
                    # Download the PDF content
                    pdf_content = driver.page_source
                    driver.quit()
                    # Note: This is a simplified approach
                    # For real Selenium PDF download, you'd need to configure download directory
                    return "Selenium PDF download requires additional configuration"
                except Exception as e:
                    if driver:
                        driver.quit()
                    raise e

    except Exception as e:
        return f"Error extracting PDF: {str(e)}"


def extract_text_from_webpage_requests(url, session=None):
    """Extract text from webpage using requests."""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        if session is None:
            session = get_session()

        time.sleep(1)
        response = session.get(url, timeout=30)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')
        return parse_html_content(soup)

    except Exception as e:
        return None, str(e)


def extract_text_from_webpage_selenium(url):
    """Extract text from webpage using Selenium."""
    if not SELENIUM_AVAILABLE:
        return None, "Selenium not available"

    driver = None
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        driver = get_selenium_driver()
        if not driver:
            return None, "Could not initialize Selenium driver"

        driver.get(url)
        time.sleep(3)  # Wait for page to load

        # Get page source and parse
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')

        driver.quit()
        return parse_html_content(soup), None

    except Exception as e:
        if driver:
            driver.quit()
        return None, str(e)


def parse_html_content(soup):
    """Parse HTML content and extract important text."""
    # Remove script and style elements
    for script in soup(["script", "style", "nav", "footer", "header"]):
        script.decompose()

    important_elements = []

    # Title
    if soup.title:
        important_elements.append(f"Title: {soup.title.string}")

    # Meta description
    meta_desc = soup.find('meta', attrs={'name': 'description'})
    if meta_desc and meta_desc.get('content'):
        important_elements.append(f"Description: {meta_desc['content']}")

    # Headings
    headings = soup.find_all(['h1', 'h2', 'h3'])
    if headings:
        important_elements.append("\nHeadings:")
        for heading in headings:
            important_elements.append(f"- {heading.get_text(strip=True)}")

    # Main content
    paragraphs = soup.find_all('p')
    if paragraphs:
        important_elements.append("\nMain Content:")
        for p in paragraphs:
            text = p.get_text(strip=True)
            if len(text) > 50:
                important_elements.append(text)

    # Lists
    lists = soup.find_all(['ul', 'ol'])
    if lists:
        important_elements.append("\nKey Points:")
        for lst in lists[:5]:
            items = lst.find_all('li')
            for item in items:
                text = item.get_text(strip=True)
                if text:
                    important_elements.append(f"• {text}")

    extracted_text = "\n".join(important_elements)
    return clean_text(extracted_text)


def extract_text_from_webpage(url, session=None, use_selenium=False):
    """
    Extract text from a webpage with fallback methods.

    Parameters:
    -----------
    url : str
        The URL of the web page
    session : requests.Session, optional
        Session object
    use_selenium : bool
        Whether to try Selenium first

    Returns:
    --------
    str
        Extracted text
    """
    # Method 1: Try requests first (unless selenium is explicitly requested)
    if not use_selenium:
        text, error = extract_text_from_webpage_requests(url, session)
        if text:
            return text
        print(f"  Requests failed: {error}, trying Selenium...")

    # Method 2: Try Selenium
    if SELENIUM_AVAILABLE:
        text, error = extract_text_from_webpage_selenium(url)
        if text:
            return text
        return f"Error extracting webpage (both methods failed): {error}"

    return "Error extracting webpage: No working method available"


def extract_text_from_local_file(file_path):
    """
    Extract text from a local file (PDF or HTML).

    Parameters:
    -----------
    file_path : str
        Path to the local file

    Returns:
    --------
    tuple
        (extracted_text, file_type)
    """
    path = Path(file_path)

    if not path.exists():
        return f"Error: File not found: {file_path}", "Unknown"

    # Check file extension
    ext = path.suffix.lower()

    if ext == '.pdf':
        text = extract_text_from_pdf_file(file_path)
        return text, "PDF"

    elif ext in ['.html', '.htm']:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                html = f.read()
            soup = BeautifulSoup(html, 'html.parser')
            text = parse_html_content(soup)
            return text, "Webpage"
        except Exception as e:
            return f"Error reading HTML file: {str(e)}", "Webpage"

    elif ext == '.txt':
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            return clean_text(text), "Text"
        except Exception as e:
            return f"Error reading text file: {str(e)}", "Text"

    else:
        return f"Unsupported file type: {ext}", "Unknown"


def clean_text(text):
    """Clean extracted text."""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'\n+', '\n', text)
    text = text.strip()
    return text


def is_pdf_url(url):
    """Check if URL points to a PDF."""
    return url.lower().endswith('.pdf') or '.pdf' in url.lower()


def is_local_file(path):
    """Check if path is a local file."""
    return not path.startswith(('http://', 'https://')) and Path(path).exists()


def extract_text_from_sources(sources, use_selenium=False):
    """
    Extract text from multiple sources (URLs or local files).

    Parameters:
    -----------
    sources : list
        List of URLs or local file paths
    use_selenium : bool
        Whether to use Selenium for web scraping

    Returns:
    --------
    pandas.DataFrame
        DataFrame with extraction results
    """
    results = []
    session = get_session()

    for source in sources:
        print(f"Processing: {source}")

        # Check if it's a local file
        if is_local_file(source):
            extracted_text, source_type = extract_text_from_local_file(source)
            print(f"  Type: Local {source_type} file")

        # Check if it's a PDF URL
        elif is_pdf_url(source):
            source_type = 'PDF'
            extracted_text = extract_text_from_pdf_url(source, session, use_selenium)

        # It's a webpage URL
        else:
            source_type = 'Webpage'
            extracted_text = extract_text_from_webpage(source, session, use_selenium)

        # Determine status
        status = 'Success' if not extracted_text.startswith('Error') else 'Failed'

        results.append({
            'source': source,
            'type': source_type,
            'extracted_text': extracted_text,
            'status': status,
            'text_length': len(extracted_text)
        })

        print(f"  Status: {status}, Text length: {len(extracted_text)}\n")

    df = pd.DataFrame(results)
    return df


def main():
    """Main function demonstrating usage."""
    print("=" * 80)
    print("Enhanced URL/File Text Extraction Script")
    print("=" * 80)
    print(f"\nSelenium available: {SELENIUM_AVAILABLE}")
    print(f"PDFPlumber available: {PDFPLUMBER_AVAILABLE}")
    print()

    # Example sources - mix of URLs and local files
    sources = [
        'www.servicenow.com/content/dam/servicenow-assets/public/en-us/doc-type/infographic/learning-paths.pdf',
        'https://www.servicenow.com/standard/resource-center/solution-brief/sb-itsm.html',
        # Add local files if you have them:
        # '/path/to/local/document.pdf',
        # '/path/to/local/page.html',
    ]

    print(f"Processing {len(sources)} sources...\n")

    # Extract with Selenium fallback
    df = extract_text_from_sources(sources, use_selenium=True)

    # Display results
    print("\n" + "=" * 80)
    print("EXTRACTION RESULTS")
    print("=" * 80)
    print(f"\nDataFrame Shape: {df.shape}")
    print("\nSummary:")
    print(df[['source', 'type', 'status', 'text_length']])

    # Save results
    output_file = 'extracted_text_results.csv'
    df.to_csv(output_file, index=False)
    print(f"\n✓ Results saved to: {output_file}")

    # Display samples
    print("\n" + "=" * 80)
    print("SAMPLE EXTRACTED TEXT")
    print("=" * 80)
    for idx, row in df.iterrows():
        print(f"\n--- Source {idx + 1}: {row['source'][:60]}... ---")
        print(f"Type: {row['type']}")
        print(f"Status: {row['status']}")
        print(f"\nText Preview (first 500 characters):")
        print(row['extracted_text'][:500])
        print("...\n")

    return df


if __name__ == "__main__":
    df = main()
