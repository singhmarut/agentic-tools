#!/bin/bash

# Create CSV header
echo "filename,order_number" > ~/Downloads/amazon_orders.csv

# Counter for progress
count=0
total=$(ls ~/Downloads/Invoices/*.pdf | wc -l)

echo "Processing $total PDF files..."

# Process each PDF file
for pdf_file in ~/Downloads/Invoices/*.pdf; do
    ((count++))
    filename=$(basename "$pdf_file")
    echo "Processing ($count/$total): $filename"

    # Extract text from PDF
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Extract order number using grep and sed
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # If no order number found, mark as NOT_FOUND
    if [ -z "$order_number" ]; then
        order_number="NOT_FOUND"
    fi

    # Append to CSV
    echo "$filename,$order_number" >> ~/Downloads/amazon_orders.csv
done

echo ""
echo "Results written to: ~/Downloads/amazon_orders.csv"

# Show summary
found_count=$(grep -v "NOT_FOUND" ~/Downloads/amazon_orders.csv | wc -l)
# Subtract 1 for header
found_count=$((found_count - 1))
echo "Order numbers found: $found_count/$total"

echo ""
echo "First few results:"
head -10 ~/Downloads/amazon_orders.csv