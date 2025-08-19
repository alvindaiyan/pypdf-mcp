#!/usr/bin/env python3


# Allow configuring Python interpreter via environment variable
import os
import sys

# Prevent re-execution loops
if "PYTHON_PATH" in os.environ and "PYTHON_PATH_USED" not in os.environ:
    python_path = os.environ["PYTHON_PATH"]
    
    # Make sure the specified path exists and is executable
    if os.path.exists(python_path) and os.access(python_path, os.X_OK):
        # Check if we're already running with the desired interpreter
        current_python = sys.executable
        if current_python != python_path:
            print(f"Switching to Python interpreter: {python_path}", file=sys.stderr)
            # Set flag to prevent further re-executions
            os.environ["PYTHON_PATH_USED"] = "1"
            # Re-execute this script with the specified Python interpreter
            os.execv(python_path, [python_path] + sys.argv)
        else:
            print(f"Already using specified Python interpreter: {python_path}", file=sys.stderr)
    else:
        print(f"Warning: PYTHON_PATH '{python_path}' is invalid or not executable, using {sys.executable}", file=sys.stderr)

from fastmcp import FastMCP

mcp = FastMCP()

@mcp.tool
def read_pdf(path: str):
    """Read pdf file and return a html string as the content

    Args:
        path: PDF file path to read

    Returns:
        a html string represent the content of the pdf file. Note the content is not 100% well formated

    """
    return pdf_to_html(pdf_path=path)


import pdfplumber
from bs4 import BeautifulSoup
import re

def pdf_to_html(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        # Extract metadata
        metadata = pdf.metadata or {}

        # Create HTML structure
        soup = BeautifulSoup('', 'html.parser')
        html = soup.new_tag('html')
        head = soup.new_tag('head')
        body = soup.new_tag('body')

        # Add metadata
        head.append(soup.new_tag('meta', charset='utf-8'))
        if metadata.get('Title'):
            title = soup.new_tag('title')
            title.string = metadata['Title']
            head.append(title)

        if metadata.get('Author'):
            author = soup.new_tag('meta')
            author['name'] = 'author'
            author['content'] = metadata['Author']
            head.append(author)

        # Add CSS for better formatting
        style = soup.new_tag('style')
        style.string = """
        body { font-family: Arial, sans-serif; margin: 40px; }
        .page { margin-bottom: 50px; page-break-after: always; }
        h1, h2, h3 { color: #333; }
        p { line-height: 1.6; margin-bottom: 10px; }
        """
        head.append(style)

        # Process each page
        for page_num, page in enumerate(pdf.pages):
            page_div = soup.new_tag('div', class_='page')

            # Extract text with formatting
            text = page.extract_text()
            if text:
                # Split into paragraphs and detect headings
                lines = text.split('\n')
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue

                    # Simple heading detection (all caps, short lines)
                    if len(line) < 100 and line.isupper() and len(line.split()) < 10:
                        heading = soup.new_tag('h2')
                        heading.string = line
                        page_div.append(heading)
                    else:
                        p = soup.new_tag('p')
                        p.string = line
                        page_div.append(p)

            body.append(page_div)

        html.append(head)
        html.append(body)
        soup.append(html)

        return str(soup.prettify())



if __name__ == "__main__":
    try:
        mcp.run(transport="stdio")
        # Above is a blocking call, there is no indication the server has started beyond being able to access the tools
    except Exception:
        # logger.exception("Error running MCP server")
        raise
