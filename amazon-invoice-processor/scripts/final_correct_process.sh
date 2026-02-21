#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
DUPLICATE_DIR="$HOME/Downloads/Invoices/duplicates"
CSV_FILE="$HOME/Downloads/amazon_invoice_final_corrected.csv"

echo "=== Final Correct Processing of Amazon Invoices ==="
echo ""
echo "Order patterns to look for:"
echo "1. Order Number: 404-7343029-8851503"
echo "2. Order # D01-3499768-8971836"
echo ""
echo "Amount pattern:"
echo "1. Invoice total ... INR242.90"
echo ""

# Create CSV header
echo "filename,order_number,amount" > "$CSV_FILE"

total_amount_str="0"
valid_count=0
processed_count=0
found_orders=0

# Process main invoice files
echo "Processing main invoice files..."
for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((processed_count++))
    filename=$(basename "$pdf_file")
    echo "Processing ($processed_count): $filename"

    # Extract text from PDF
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Look for order number - try multiple patterns
    order_number=""

    # Pattern 1: Order Number: 404-7343029-8851503
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # Pattern 2: Order # D01-3499768-8971836 (flexible prefix)
    if [ -z "$order_number" ]; then
        order_number=$(echo "$text" | grep -o "Order # [A-Z0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order # //')
    fi

    # Look for amount - search for INR followed by digits near "Invoice total"
    amount=""

    # Look for line containing "Invoice total" then extract INR amount from nearby text
    invoice_total_section=$(echo "$text" | grep -A5 -B5 "Invoice total")
    if [ -n "$invoice_total_section" ]; then
        amount=$(echo "$invoice_total_section" | grep -o "INR[0-9,]\+\.[0-9]\+" | head -1 | sed 's/INR//' | sed 's/,//g')
    fi

    # Set defaults if not found
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00"

    # Add to CSV
    echo "$filename,$order_number,$amount" >> "$CSV_FILE"

    # Count found orders and valid amounts
    if [ "$order_number" != "NOT_FOUND" ]; then
        ((found_orders++))
        echo "  ✓ Found Order: $order_number"
    else
        echo "  ⚠ No order found"
    fi

    # Add to total if valid amount
    if [ "$amount" != "0.00" ]; then
        total_amount_str=$(echo "$total_amount_str + $amount" | bc)
        ((valid_count++))
        echo "    Amount: INR$amount"
    else
        echo "    No amount found"
    fi
done

# Add summary to CSV
echo "" >> "$CSV_FILE"
echo "=== FINAL SUMMARY ===" >> "$CSV_FILE"
echo "Total invoices processed,$processed_count," >> "$CSV_FILE"
echo "Orders found,$found_orders," >> "$CSV_FILE"
echo "Valid amounts found,$valid_count," >> "$CSV_FILE"
echo "Total amount,INR$total_amount_str," >> "$CSV_FILE"

echo ""
echo "=== FINAL CORRECTED RESULTS ==="
echo "✅ Total invoices processed: $processed_count"
echo "✅ Orders found: $found_orders"
echo "✅ Valid amounts found: $valid_count"
echo "✅ Total amount: INR$total_amount_str"
echo ""
echo "📄 Final corrected CSV: $CSV_FILE"
echo ""

# Show breakdown
echo "Files with orders found:"
grep -v "NOT_FOUND\|SUMMARY\|filename\|^$" "$CSV_FILE" | head -10

echo ""
echo "Files still missing orders:"
grep "NOT_FOUND" "$CSV_FILE" | grep -v "SUMMARY" | wc -l | xargs echo "Count:"

echo ""
echo "Sample of missing order files:"
grep "NOT_FOUND" "$CSV_FILE" | grep -v "SUMMARY" | head -5