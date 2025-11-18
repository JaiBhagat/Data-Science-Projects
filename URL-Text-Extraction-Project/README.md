# URL Text Extraction Project

This project provides a Python script to extract important text from URLs (both web pages and PDFs) and store the results in a pandas DataFrame.

## Features

- Extract text from PDF files
- Extract important text from web pages (headings, paragraphs, lists, meta descriptions)
- Handle a list of URLs automatically
- Store results in a structured pandas DataFrame
- Export results to CSV
- Error handling for failed extractions

## Installation

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the script with the default URLs:

```bash
python extract_text_from_urls.py
```

### Custom Usage

You can modify the script or use it as a module in your own code:

```python
from extract_text_from_urls import extract_text_from_urls

# Define your list of URLs
urls = [
    'https://example.com/document.pdf',
    'https://example.com/webpage.html',
    # Add more URLs...
]

# Extract text and get DataFrame
df = extract_text_from_urls(urls)

# Work with the DataFrame
print(df.head())
print(df['extracted_text'][0])  # View extracted text from first URL

# Save to CSV
df.to_csv('my_results.csv', index=False)
```

## DataFrame Structure

The resulting DataFrame contains the following columns:

- **url**: The original URL
- **type**: Type of content ('PDF' or 'Webpage')
- **extracted_text**: The extracted text content
- **status**: Extraction status ('Success' or 'Failed')
- **text_length**: Length of extracted text

## Functions

### `extract_text_from_pdf(pdf_url)`
Extracts text from a PDF URL.

### `extract_text_from_webpage(url)`
Extracts important text from a web page including titles, headings, paragraphs, and lists.

### `extract_text_from_urls(urls)`
Main function that processes a list of URLs and returns a DataFrame.

### `clean_text(text)`
Cleans extracted text by removing excessive whitespace.

### `is_pdf_url(url)`
Determines if a URL points to a PDF file.

## Example Output

```
Processing: www.servicenow.com/content/dam/servicenow-assets/public/en-us/doc-type/infographic/learning-paths.pdf
  Status: Success, Text length: 1234

Processing: https://www.servicenow.com/standard/resource-center/solution-brief/sb-itsm.html
  Status: Success, Text length: 5678

DataFrame Shape: (2, 5)
Results saved to: extracted_text_results.csv
```

## Notes

- The script automatically adds 'https://' to URLs that don't have a protocol
- PDFs are identified by the '.pdf' extension in the URL
- Web pages are parsed to extract only important content (titles, headings, main paragraphs, lists)
- Failed extractions are logged with error messages in the 'extracted_text' column

## Error Handling

If a URL fails to load or text extraction fails, the script will:
- Continue processing remaining URLs
- Mark the status as 'Failed'
- Include the error message in the 'extracted_text' column
