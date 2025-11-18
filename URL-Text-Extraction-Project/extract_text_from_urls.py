"""
URL Text Extraction Script
Extracts important text from web pages and PDFs from a list of URLs
and stores the results in a pandas DataFrame.
"""

import requests
import pandas as pd
from io import BytesIO
from urllib.parse import urlparse
import re
from bs4 import BeautifulSoup
import PyPDF2
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def get_session():
    """
    Create a requests session with retry logic and comprehensive headers.

    Returns:
    --------
    requests.Session
        Configured session object
    """
    session = requests.Session()

    # Configure retry strategy
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["HEAD", "GET", "OPTIONS"]
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    # Comprehensive headers to mimic a real browser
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


def extract_text_from_pdf(pdf_url, session=None):
    """
    Extract text from a PDF URL.

    Parameters:
    -----------
    pdf_url : str
        The URL of the PDF file
    session : requests.Session, optional
        Session object with configured headers

    Returns:
    --------
    str
        Extracted text from the PDF
    """
    try:
        # Add https:// if not present
        if not pdf_url.startswith(('http://', 'https://')):
            pdf_url = 'https://' + pdf_url

        # Use session if provided, otherwise create a new one
        if session is None:
            session = get_session()

        # Download the PDF
        time.sleep(1)  # Be respectful with rate limiting
        response = session.get(pdf_url, timeout=30)
        response.raise_for_status()

        # Read PDF content
        pdf_file = BytesIO(response.content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)

        # Extract text from all pages
        text = ""
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text += page.extract_text() + "\n"

        return clean_text(text)

    except Exception as e:
        return f"Error extracting PDF: {str(e)}"


def extract_text_from_webpage(url, session=None):
    """
    Extract important text from a web page.

    Parameters:
    -----------
    url : str
        The URL of the web page
    session : requests.Session, optional
        Session object with configured headers

    Returns:
    --------
    str
        Extracted text from the web page
    """
    try:
        # Add https:// if not present
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        # Use session if provided, otherwise create a new one
        if session is None:
            session = get_session()

        # Fetch the web page
        time.sleep(1)  # Be respectful with rate limiting
        response = session.get(url, timeout=30)
        response.raise_for_status()

        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()

        # Extract text from important elements
        important_elements = []

        # Title
        if soup.title:
            important_elements.append(f"Title: {soup.title.string}")

        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            important_elements.append(f"Description: {meta_desc['content']}")

        # Headings (h1, h2, h3)
        headings = soup.find_all(['h1', 'h2', 'h3'])
        if headings:
            important_elements.append("\nHeadings:")
            for heading in headings:
                important_elements.append(f"- {heading.get_text(strip=True)}")

        # Main content (paragraphs)
        paragraphs = soup.find_all('p')
        if paragraphs:
            important_elements.append("\nMain Content:")
            for p in paragraphs:
                text = p.get_text(strip=True)
                if len(text) > 50:  # Only include substantial paragraphs
                    important_elements.append(text)

        # Lists
        lists = soup.find_all(['ul', 'ol'])
        if lists:
            important_elements.append("\nKey Points:")
            for lst in lists[:5]:  # Limit to first 5 lists
                items = lst.find_all('li')
                for item in items:
                    text = item.get_text(strip=True)
                    if text:
                        important_elements.append(f"• {text}")

        extracted_text = "\n".join(important_elements)
        return clean_text(extracted_text)

    except Exception as e:
        return f"Error extracting webpage: {str(e)}"


def clean_text(text):
    """
    Clean extracted text by removing excessive whitespace and special characters.

    Parameters:
    -----------
    text : str
        The text to clean

    Returns:
    --------
    str
        Cleaned text
    """
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove excessive newlines
    text = re.sub(r'\n+', '\n', text)
    # Strip leading/trailing whitespace
    text = text.strip()
    return text


def is_pdf_url(url):
    """
    Check if a URL points to a PDF file.

    Parameters:
    -----------
    url : str
        The URL to check

    Returns:
    --------
    bool
        True if URL is a PDF, False otherwise
    """
    return url.lower().endswith('.pdf') or '.pdf' in url.lower()


def extract_text_from_urls(urls):
    """
    Extract text from a list of URLs (both web pages and PDFs) and store in a DataFrame.

    Parameters:
    -----------
    urls : list
        List of URLs to extract text from

    Returns:
    --------
    pandas.DataFrame
        DataFrame with columns: 'url', 'type', 'extracted_text', 'status'
    """
    results = []

    # Create a shared session for all requests
    session = get_session()

    for url in urls:
        print(f"Processing: {url}")

        # Determine if it's a PDF or webpage
        if is_pdf_url(url):
            url_type = 'PDF'
            extracted_text = extract_text_from_pdf(url, session)
        else:
            url_type = 'Webpage'
            extracted_text = extract_text_from_webpage(url, session)

        # Determine status
        status = 'Success' if not extracted_text.startswith('Error') else 'Failed'

        results.append({
            'url': url,
            'type': url_type,
            'extracted_text': extracted_text,
            'status': status,
            'text_length': len(extracted_text)
        })

        print(f"  Status: {status}, Text length: {len(extracted_text)}\n")

    # Create DataFrame
    df = pd.DataFrame(results)
    return df


def main():
    """
    Main function to demonstrate the text extraction functionality.
    """
    # List of URLs to process
    urls = [
        'www.servicenow.com/content/dam/servicenow-assets/public/en-us/doc-type/infographic/learning-paths.pdf',
        'https://www.servicenow.com/standard/resource-center/solution-brief/sb-itsm.html'
    ]

    print("=" * 80)
    print("URL Text Extraction Script")
    print("=" * 80)
    print(f"\nProcessing {len(urls)} URLs...\n")

    # Extract text from URLs
    df = extract_text_from_urls(urls)

    # Display results
    print("\n" + "=" * 80)
    print("EXTRACTION RESULTS")
    print("=" * 80)
    print(f"\nDataFrame Shape: {df.shape}")
    print(f"\nDataFrame Columns: {list(df.columns)}")
    print("\nSummary:")
    print(df[['url', 'type', 'status', 'text_length']])

    # Save to CSV
    output_file = 'extracted_text_results.csv'
    df.to_csv(output_file, index=False)
    print(f"\n✓ Results saved to: {output_file}")

    # Display sample of extracted text
    print("\n" + "=" * 80)
    print("SAMPLE EXTRACTED TEXT")
    print("=" * 80)
    for idx, row in df.iterrows():
        print(f"\n--- URL {idx + 1}: {row['url'][:60]}... ---")
        print(f"Type: {row['type']}")
        print(f"Status: {row['status']}")
        print(f"\nText Preview (first 500 characters):")
        print(row['extracted_text'][:500])
        print("...\n")

    return df


if __name__ == "__main__":
    df = main()
