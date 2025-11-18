"""
Simple Workaround: Download files manually, then process them locally
This script processes local PDF and HTML files
"""

import pandas as pd
from pathlib import Path
import re
from bs4 import BeautifulSoup
import PyPDF2
from io import BytesIO

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    print("Note: Install pdfplumber for better PDF extraction: pip install pdfplumber")


def extract_text_from_pdf(file_path):
    """
    Extract text from a local PDF file.

    Parameters:
    -----------
    file_path : str or Path
        Path to the PDF file

    Returns:
    --------
    str
        Extracted text
    """
    try:
        file_path = Path(file_path)

        # Method 1: Try pdfplumber (better quality)
        if PDFPLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(file_path) as pdf:
                    text = ""
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"

                    if text.strip():
                        return clean_text(text)
            except Exception as e:
                print(f"  pdfplumber failed, trying PyPDF2...")

        # Method 2: Fall back to PyPDF2
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            text = ""
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            return clean_text(text)

    except Exception as e:
        return f"Error extracting PDF: {str(e)}"


def extract_text_from_html(file_path):
    """
    Extract text from a local HTML file.

    Parameters:
    -----------
    file_path : str or Path
        Path to the HTML file

    Returns:
    --------
    str
        Extracted text
    """
    try:
        file_path = Path(file_path)

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            html = f.read()

        soup = BeautifulSoup(html, 'html.parser')

        # Remove unwanted elements
        for element in soup(["script", "style", "nav", "footer", "header", "meta", "link"]):
            element.decompose()

        important_elements = []

        # Title
        if soup.title and soup.title.string:
            important_elements.append(f"Title: {soup.title.string.strip()}")

        # Meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc and meta_desc.get('content'):
            important_elements.append(f"Description: {meta_desc['content']}")

        # All headings
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        if headings:
            important_elements.append("\n=== HEADINGS ===")
            for heading in headings:
                text = heading.get_text(strip=True)
                if text:
                    important_elements.append(f"{heading.name.upper()}: {text}")

        # Main content - paragraphs
        paragraphs = soup.find_all('p')
        if paragraphs:
            important_elements.append("\n=== MAIN CONTENT ===")
            for p in paragraphs:
                text = p.get_text(strip=True)
                if len(text) > 30:  # Only substantial paragraphs
                    important_elements.append(text)

        # Lists
        lists = soup.find_all(['ul', 'ol'])
        if lists:
            important_elements.append("\n=== KEY POINTS ===")
            for lst in lists:
                items = lst.find_all('li', recursive=False)
                for item in items:
                    text = item.get_text(strip=True)
                    if text:
                        important_elements.append(f"• {text}")

        # Tables
        tables = soup.find_all('table')
        if tables:
            important_elements.append("\n=== TABLES ===")
            for idx, table in enumerate(tables[:3]):  # Limit to first 3 tables
                important_elements.append(f"\nTable {idx + 1}:")
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if cells:
                        row_text = " | ".join([cell.get_text(strip=True) for cell in cells])
                        if row_text:
                            important_elements.append(row_text)

        extracted_text = "\n".join(important_elements)
        return clean_text(extracted_text)

    except Exception as e:
        return f"Error extracting HTML: {str(e)}"


def extract_text_from_txt(file_path):
    """Extract text from a plain text file."""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        return clean_text(text)
    except Exception as e:
        return f"Error reading text file: {str(e)}"


def clean_text(text):
    """Clean extracted text by removing excessive whitespace."""
    # Remove excessive whitespace
    text = re.sub(r' +', ' ', text)
    # Limit consecutive newlines to 2
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Remove leading/trailing whitespace from each line
    lines = [line.strip() for line in text.split('\n')]
    text = '\n'.join(lines)
    return text.strip()


def process_files(file_paths, url_mapping=None):
    """
    Process multiple local files and create a DataFrame.

    Parameters:
    -----------
    file_paths : list
        List of file paths to process
    url_mapping : dict, optional
        Mapping of file paths to original URLs (for reference)

    Returns:
    --------
    pandas.DataFrame
        DataFrame with extraction results
    """
    results = []

    for file_path in file_paths:
        file_path = Path(file_path)
        print(f"Processing: {file_path.name}")

        if not file_path.exists():
            print(f"  Error: File not found!")
            results.append({
                'file_name': file_path.name,
                'file_path': str(file_path),
                'original_url': url_mapping.get(str(file_path), 'N/A') if url_mapping else 'N/A',
                'type': 'Unknown',
                'extracted_text': f"Error: File not found: {file_path}",
                'status': 'Failed',
                'text_length': 0
            })
            continue

        # Determine file type and extract
        ext = file_path.suffix.lower()

        if ext == '.pdf':
            file_type = 'PDF'
            extracted_text = extract_text_from_pdf(file_path)
        elif ext in ['.html', '.htm']:
            file_type = 'HTML'
            extracted_text = extract_text_from_html(file_path)
        elif ext == '.txt':
            file_type = 'Text'
            extracted_text = extract_text_from_txt(file_path)
        else:
            file_type = 'Unknown'
            extracted_text = f"Error: Unsupported file type: {ext}"

        # Determine status
        status = 'Success' if not extracted_text.startswith('Error') else 'Failed'

        results.append({
            'file_name': file_path.name,
            'file_path': str(file_path),
            'original_url': url_mapping.get(str(file_path), 'N/A') if url_mapping else 'N/A',
            'type': file_type,
            'extracted_text': extracted_text,
            'status': status,
            'text_length': len(extracted_text)
        })

        print(f"  Type: {file_type}")
        print(f"  Status: {status}")
        print(f"  Text length: {len(extracted_text)}\n")

    return pd.DataFrame(results)


def main():
    """
    Example usage - Process files from a directory.

    INSTRUCTIONS:
    1. Manually download the PDFs and HTML pages you need
    2. Save them to a folder (e.g., 'downloads/')
    3. Update the file_paths list below with your files
    4. Run this script
    """

    print("=" * 80)
    print("Local File Text Extraction Script")
    print("=" * 80)
    print()

    # Example 1: Process specific files
    file_paths = [
        # Add your downloaded files here:
        # 'downloads/learning-paths.pdf',
        # 'downloads/sb-itsm.html',
    ]

    # Optional: Map files to their original URLs for reference
    url_mapping = {
        # 'downloads/learning-paths.pdf': 'www.servicenow.com/content/dam/.../learning-paths.pdf',
        # 'downloads/sb-itsm.html': 'https://www.servicenow.com/.../sb-itsm.html',
    }

    # Example 2: Process all files in a directory
    downloads_dir = Path('downloads')
    if downloads_dir.exists():
        # Get all PDF and HTML files
        pdf_files = list(downloads_dir.glob('*.pdf'))
        html_files = list(downloads_dir.glob('*.html')) + list(downloads_dir.glob('*.htm'))
        txt_files = list(downloads_dir.glob('*.txt'))

        file_paths = pdf_files + html_files + txt_files
        print(f"Found {len(file_paths)} files in '{downloads_dir}':")
        print(f"  - {len(pdf_files)} PDF files")
        print(f"  - {len(html_files)} HTML files")
        print(f"  - {len(txt_files)} Text files")
        print()

    if not file_paths:
        print("No files to process!")
        print("\nTo use this script:")
        print("1. Create a 'downloads' folder in this directory")
        print("2. Manually download your PDFs and HTML pages to that folder")
        print("3. Run this script again")
        print("\nAlternatively, update the file_paths list in the main() function")
        return None

    # Process all files
    df = process_files(file_paths, url_mapping)

    # Display results
    print("\n" + "=" * 80)
    print("EXTRACTION RESULTS")
    print("=" * 80)
    print(f"\nProcessed {len(df)} files")
    print(f"Successful: {len(df[df['status'] == 'Success'])}")
    print(f"Failed: {len(df[df['status'] == 'Failed'])}")
    print("\nSummary:")
    print(df[['file_name', 'type', 'status', 'text_length']])

    # Save to CSV
    output_file = 'extracted_text_results.csv'
    df.to_csv(output_file, index=False)
    print(f"\n✓ Results saved to: {output_file}")

    # Display sample text
    print("\n" + "=" * 80)
    print("SAMPLE EXTRACTED TEXT")
    print("=" * 80)
    for idx, row in df.iterrows():
        if row['status'] == 'Success':
            print(f"\n--- File: {row['file_name']} ---")
            print(f"Type: {row['type']}")
            print(f"Text length: {row['text_length']}")
            print(f"\nPreview (first 500 characters):")
            print(row['extracted_text'][:500])
            print("...\n")

    return df


if __name__ == "__main__":
    df = main()
