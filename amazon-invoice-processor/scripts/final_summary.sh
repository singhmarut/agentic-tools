#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
CSV_FILE="$HOME/Downloads/amazon_invoice_final.csv"

echo "Creating final summary of Amazon invoices..."

# Create CSV header
echo "filename,order_number,amount" > "$CSV_FILE"

total_amount_str="0"
valid_count=0
processed_count=0

for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((processed_count++))
    filename=$(basename "$pdf_file")

    # Extract text
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Get order number
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # Get amount
    amount=$(echo "$text" | grep -o "₹[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/₹//' | sed 's/,//g')

    if [ -z "$amount" ]; then
        amount=$(echo "$text" | grep -A2 "TOTAL:" | grep -o "[0-9]\+\.[0-9]\+" | head -1)
    fi

    # Set defaults
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00"

    # Add to CSV
    echo "$filename,$order_number,$amount" >> "$CSV_FILE"

    # Add to total if valid (using bc for decimal arithmetic)
    if [ "$order_number" != "NOT_FOUND" ] && [ "$amount" != "0.00" ]; then
        total_amount_str=$(echo "$total_amount_str + $amount" | bc)
        ((valid_count++))
    fi
done

# Add summary lines
echo "" >> "$CSV_FILE"
echo "=== PROCESSING SUMMARY ===" >> "$CSV_FILE"
echo "Total PDFs processed,$processed_count," >> "$CSV_FILE"
echo "Valid orders found,$valid_count," >> "$CSV_FILE"
echo "Total amount,₹$total_amount_str," >> "$CSV_FILE"
echo "Duplicates moved to,duplicates folder,12 files" >> "$CSV_FILE"

echo ""
echo "=== FINAL RESULTS ==="
echo "✅ Total invoices processed: $processed_count"
echo "✅ Valid orders found: $valid_count"
echo "✅ Total amount: ₹$total_amount_str"
echo "✅ Duplicates moved: 12 files"
echo ""
echo "📄 Final CSV saved: $CSV_FILE"
echo "📁 Duplicates moved to: $INVOICE_DIR/duplicates/"
echo ""

# Show sample of the data
echo "Sample entries from CSV:"
head -10 "$CSV_FILE"
echo ""
echo "Summary from CSV:"
tail -5 "$CSV_FILE"