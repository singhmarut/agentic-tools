#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
DUPLICATE_DIR="$HOME/Downloads/Invoices/duplicates"
CSV_FILE="$HOME/Downloads/amazon_invoice_corrected.csv"

echo "=== Reprocessing Amazon Invoices with Correct Patterns ==="
echo ""
echo "Looking for order patterns:"
echo "1. Order Number: 404-7343029-8851503"
echo "2. Order # D01-8743736-4722266"
echo ""
echo "Looking for amount pattern:"
echo "1. Invoice total INR722.00"
echo ""

# Create CSV header
echo "filename,order_number,amount" > "$CSV_FILE"

total_amount_str="0"
valid_count=0
processed_count=0

# Process main invoice files
echo "Processing main invoice files..."
for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((processed_count++))
    filename=$(basename "$pdf_file")
    echo "Processing ($processed_count): $filename"

    # Extract text from PDF
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Look for order number - try both patterns
    order_number=""

    # Pattern 1: Order Number: 404-7343029-8851503
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # Pattern 2: Order # D01-8743736-4722266 (if first pattern not found)
    if [ -z "$order_number" ]; then
        order_number=$(echo "$text" | grep -o "Order # [A-Z][0-9]\{2\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order # //')
    fi

    # Look for amount - Invoice total INR722.00
    amount=$(echo "$text" | grep -o "Invoice total INR[0-9,]\+\.[0-9]\+" | sed 's/Invoice total INR//' | sed 's/,//g')

    # Set defaults if not found
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00"

    # Add to CSV
    echo "$filename,$order_number,$amount" >> "$CSV_FILE"

    # Add to total if valid
    if [ "$order_number" != "NOT_FOUND" ] && [ "$amount" != "0.00" ]; then
        total_amount_str=$(echo "$total_amount_str + $amount" | bc)
        ((valid_count++))
        echo "  ✓ Order: $order_number, Amount: INR$amount"
    else
        echo "  ⚠ Order: $order_number, Amount: INR$amount"
    fi
done

# Also check duplicate files to see if they have different order patterns
echo ""
echo "Checking duplicate files for missed orders..."
duplicate_count=0
for pdf_file in "$DUPLICATE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((duplicate_count++))
    filename=$(basename "$pdf_file")
    echo "Checking duplicate ($duplicate_count): $filename"

    # Extract text from PDF
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Look for order number - try both patterns
    order_number=""

    # Pattern 1: Order Number: 404-7343029-8851503
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # Pattern 2: Order # D01-8743736-4722266
    if [ -z "$order_number" ]; then
        order_number=$(echo "$text" | grep -o "Order # [A-Z][0-9]\{2\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order # //')
    fi

    # Look for amount
    amount=$(echo "$text" | grep -o "Invoice total INR[0-9,]\+\.[0-9]\+" | sed 's/Invoice total INR//' | sed 's/,//g')

    # Set defaults
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00"

    echo "  Duplicate - Order: $order_number, Amount: INR$amount"
done

# Add summary to CSV
echo "" >> "$CSV_FILE"
echo "=== CORRECTED SUMMARY ===" >> "$CSV_FILE"
echo "Total main invoices,$processed_count," >> "$CSV_FILE"
echo "Valid orders found,$valid_count," >> "$CSV_FILE"
echo "Total amount,INR$total_amount_str," >> "$CSV_FILE"
echo "Duplicate files checked,$duplicate_count," >> "$CSV_FILE"

echo ""
echo "=== CORRECTED RESULTS ==="
echo "✅ Main invoices processed: $processed_count"
echo "✅ Valid orders found: $valid_count"
echo "✅ Total amount: INR$total_amount_str"
echo "📁 Duplicate files checked: $duplicate_count"
echo ""
echo "📄 Corrected CSV saved: $CSV_FILE"
echo ""

# Show files that still have NOT_FOUND orders
echo "Files still with NOT_FOUND orders:"
grep "NOT_FOUND" "$CSV_FILE" | grep -v "SUMMARY"

echo ""
echo "Files with valid orders and amounts:"
grep -v "NOT_FOUND\|SUMMARY\|filename" "$CSV_FILE" | grep -v "^$" | head -10