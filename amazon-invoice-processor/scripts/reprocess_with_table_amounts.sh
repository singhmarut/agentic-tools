#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
CSV_FILE="$HOME/Downloads/amazon_invoice_with_table_amounts.csv"

echo "=== Reprocessing with Table Amount Extraction ==="
echo ""
echo "Amount extraction patterns:"
echo "1. Modern format: Invoice total INR242.90"
echo "2. Table format: Total Amount column + TOTAL: row"
echo ""

# Create CSV header
echo "filename,order_number,amount,amount_source" > "$CSV_FILE"

total_amount_str="0"
valid_orders=0
valid_amounts=0
processed_count=0

echo "Processing all invoice files with improved amount extraction..."

for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((processed_count++))
    filename=$(basename "$pdf_file")

    echo "Processing ($processed_count): $filename"

    # Extract text from PDF
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # === ORDER NUMBER EXTRACTION ===
    order_number=""

    # Pattern 1: Order Number: 404-7343029-8851503
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # Pattern 2: Order # followed by order number on next line(s)
    if [ -z "$order_number" ]; then
        line_num=$(echo "$text" | grep -n "Order #$" | cut -d: -f1)
        if [ -n "$line_num" ]; then
            order_number=$(echo "$text" | sed -n "$((line_num+1)),$((line_num+3))p" | grep -o "[A-Z][0-9]\{2\}-[0-9]\{7\}-[0-9]\{7\}" | head -1)
        fi
    fi

    # === AMOUNT EXTRACTION ===
    amount=""
    amount_source=""

    # Method 1: Modern format - Invoice total INR242.90
    if echo "$text" | grep -q "Invoice total"; then
        invoice_section=$(echo "$text" | grep -A10 -B5 "Invoice total")
        amount=$(echo "$invoice_section" | grep -o "INR[0-9,]\+\.[0-9]\+" | head -1 | sed 's/INR//' | sed 's/,//g')
        if [ -n "$amount" ]; then
            amount_source="modern_format"
        fi
    fi

    # Method 2: Table format - look for TOTAL: followed by amount
    if [ -z "$amount" ]; then
        # Look for "TOTAL:" followed by amount in rupees
        total_line=$(echo "$text" | grep "TOTAL:")
        if [ -n "$total_line" ]; then
            # Extract rupee amounts from the TOTAL line
            amount=$(echo "$total_line" | grep -o "₹[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/₹//' | sed 's/,//g')
            if [ -n "$amount" ]; then
                amount_source="table_total"
            fi
        fi
    fi

    # Method 3: Table format - look in Total Amount column
    if [ -z "$amount" ]; then
        # Look for "Total Amount" column and extract the largest amount
        if echo "$text" | grep -q "Total.*Amount"; then
            # Get all rupee amounts from the text and pick the largest one (likely the total)
            amounts=$(echo "$text" | grep -o "₹[0-9,]\+\.[0-9]\+" | sed 's/₹//' | sed 's/,//g')
            if [ -n "$amounts" ]; then
                # Find the maximum amount (assuming it's the total)
                amount=$(echo "$amounts" | sort -nr | head -1)
                amount_source="table_column"
            fi
        fi
    fi

    # Method 4: Look for "Amount in Words" section (usually after the total)
    if [ -z "$amount" ]; then
        words_section=$(echo "$text" | grep -B5 "Amount in Words")
        if [ -n "$words_section" ]; then
            amount=$(echo "$words_section" | grep -o "₹[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/₹//' | sed 's/,//g')
            if [ -n "$amount" ]; then
                amount_source="words_section"
            fi
        fi
    fi

    # Set defaults
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00" && amount_source="not_found"

    # Add to CSV
    echo "$filename,$order_number,$amount,$amount_source" >> "$CSV_FILE"

    # Count and display
    if [ "$order_number" != "NOT_FOUND" ]; then
        ((valid_orders++))
        echo "  ✓ Order: $order_number"
    else
        echo "  ✗ No order found"
    fi

    if [ "$amount" != "0.00" ]; then
        ((valid_amounts++))
        total_amount_str=$(echo "$total_amount_str + $amount" | bc)
        echo "    Amount: ₹$amount ($amount_source)"
    else
        echo "    No amount found"
    fi
done

# Add summary to CSV
echo "" >> "$CSV_FILE"
echo "=== IMPROVED EXTRACTION SUMMARY ===" >> "$CSV_FILE"
echo "Total invoices processed,$processed_count," >> "$CSV_FILE"
echo "Valid orders found,$valid_orders," >> "$CSV_FILE"
echo "Valid amounts found,$valid_amounts," >> "$CSV_FILE"
echo "Total amount,₹$total_amount_str," >> "$CSV_FILE"

# Final results
echo ""
echo "=== IMPROVED RESULTS ==="
echo "✅ Total invoices processed: $processed_count"
echo "✅ Valid orders found: $valid_orders"
echo "✅ Valid amounts found: $valid_amounts"
echo "✅ Total amount: ₹$total_amount_str"
echo ""
echo "📄 CSV with improved extraction: $CSV_FILE"
echo ""

# Show extraction method breakdown
echo "Extraction method breakdown:"
echo "Modern format: $(grep "modern_format" "$CSV_FILE" | wc -l)"
echo "Table total: $(grep "table_total" "$CSV_FILE" | wc -l)"
echo "Table column: $(grep "table_column" "$CSV_FILE" | wc -l)"
echo "Words section: $(grep "words_section" "$CSV_FILE" | wc -l)"
echo "Not found: $(grep "not_found" "$CSV_FILE" | wc -l)"

echo ""
echo "Sample entries with amounts:"
grep -v "0.00\|filename\|SUMMARY" "$CSV_FILE" | grep -v "^$" | head -10