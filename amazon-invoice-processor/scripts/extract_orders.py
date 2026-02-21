#!/usr/bin/env python3
import os
import re
import csv
import PyPDF2
from pathlib import Path

def extract_order_number_from_pdf(pdf_path):
    """Extract order number from a PDF file."""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text()

        # Look for order number pattern: Order Number: XXX-XXXXXXX-XXXXXXX
        pattern = r'Order Number:\s*(\d{3}-\d{7}-\d{7})'
        match = re.search(pattern, text)

        if match:
            return match.group(1)
        else:
            print(f"No order number found in {pdf_path}")
            return None

    except Exception as e:
        print(f"Error processing {pdf_path}: {e}")
        return None

def main():
    invoice_dir = Path("/Users/marutsingh/Downloads/Invoices")
    output_file = Path("/Users/marutsingh/Downloads/amazon_orders.csv")

    # Get all PDF files
    pdf_files = list(invoice_dir.glob("*.pdf"))
    pdf_files.sort()  # Sort for consistent ordering

    results = []

    print(f"Processing {len(pdf_files)} PDF files...")

    for pdf_file in pdf_files:
        print(f"Processing: {pdf_file.name}")
        order_number = extract_order_number_from_pdf(pdf_file)

        results.append({
            'filename': pdf_file.name,
            'order_number': order_number if order_number else 'NOT_FOUND'
        })

    # Write to CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['filename', 'order_number']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for result in results:
            writer.writerow(result)

    print(f"\nResults written to: {output_file}")
    print(f"Processed {len(results)} files")

    # Print summary
    found_count = sum(1 for r in results if r['order_number'] != 'NOT_FOUND')
    print(f"Order numbers found: {found_count}/{len(results)}")

if __name__ == "__main__":
    main()