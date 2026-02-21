#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
DUPLICATE_DIR="$HOME/Downloads/Invoices/duplicates"
CSV_FILE="$HOME/Downloads/amazon_invoice_complete.csv"
TEMP_DIR="/tmp/amazon_processing"

mkdir -p "$TEMP_DIR"

echo "=== Ultimate Amazon Invoice Processing ==="
echo ""
echo "Order patterns:"
echo "1. Order Number: 404-7343029-8851503"
echo "2. Order #[newline]D01-3499768-8971836"
echo ""
echo "Amount pattern: Invoice total ... INR242.90"
echo ""

# Create CSV header
echo "filename,order_number,amount" > "$CSV_FILE"

total_amount_str="0"
valid_orders=0
valid_amounts=0
processed_count=0

echo "Processing all invoice files..."

for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((processed_count++))
    filename=$(basename "$pdf_file")
    temp_text="$TEMP_DIR/$(basename "$pdf_file").txt"

    echo "Processing ($processed_count): $filename"

    # Extract text from PDF to temp file
    pdftotext "$pdf_file" "$temp_text" 2>/dev/null

    # Look for order number - try multiple patterns
    order_number=""

    # Pattern 1: Order Number: 404-7343029-8851503 (same line)
    order_number=$(grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" "$temp_text" | sed 's/Order Number: //')

    # Pattern 2: Order # followed by order number on next line(s)
    if [ -z "$order_number" ]; then
        # Find line number of "Order #"
        line_num=$(grep -n "Order #$" "$temp_text" | cut -d: -f1)
        if [ -n "$line_num" ]; then
            # Look at the next few lines for the order number pattern
            order_number=$(sed -n "$((line_num+1)),$((line_num+3))p" "$temp_text" | grep -o "[A-Z][0-9]\{2\}-[0-9]\{7\}-[0-9]\{7\}" | head -1)
        fi
    fi

    # Look for amount - search for INR amount near "Invoice total"
    amount=""
    if grep -q "Invoice total" "$temp_text"; then
        # Extract section around "Invoice total"
        invoice_section=$(grep -A10 -B5 "Invoice total" "$temp_text")
        amount=$(echo "$invoice_section" | grep -o "INR[0-9,]\+\.[0-9]\+" | head -1 | sed 's/INR//' | sed 's/,//g')
    fi

    # Set defaults if not found
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00"

    # Add to CSV
    echo "$filename,$order_number,$amount" >> "$CSV_FILE"

    # Count and display results
    if [ "$order_number" != "NOT_FOUND" ]; then
        ((valid_orders++))
        echo "  ✓ Order: $order_number"
    else
        echo "  ✗ No order found"
    fi

    if [ "$amount" != "0.00" ]; then
        ((valid_amounts++))
        total_amount_str=$(echo "$total_amount_str + $amount" | bc)
        echo "    Amount: INR$amount"
    else
        echo "    No amount found"
    fi

    # Clean up temp file
    rm -f "$temp_text"
done

# Now check for duplicates based on order numbers
echo ""
echo "Checking for duplicates..."

# Create a list of all valid order numbers
valid_order_file="$TEMP_DIR/valid_orders.txt"
grep -v "NOT_FOUND\|filename\|SUMMARY" "$CSV_FILE" | grep -v "^$" > "$valid_order_file"

# Find duplicates
duplicate_orders=$(cut -d',' -f2 "$valid_order_file" | sort | uniq -d)
moved_duplicates=0

if [ -n "$duplicate_orders" ]; then
    echo "Found duplicate orders, moving to duplicates folder:"

    for dup_order in $duplicate_orders; do
        echo "  Duplicate order: $dup_order"

        # Find all files with this order, keep first occurrence
        files_with_order=$(grep ",$dup_order," "$CSV_FILE" | cut -d',' -f1)
        first_file=""

        for file in $files_with_order; do
            if [ -z "$first_file" ]; then
                first_file="$file"
                echo "    Keeping: $file"
            else
                echo "    Moving: $file"
                mv "$INVOICE_DIR/$file" "$DUPLICATE_DIR/"
                # Remove from CSV
                grep -v "^$file," "$CSV_FILE" > "$TEMP_DIR/temp_csv"
                mv "$TEMP_DIR/temp_csv" "$CSV_FILE"
                ((moved_duplicates++))
            fi
        done
    done
fi

# Add final summary to CSV
echo "" >> "$CSV_FILE"
echo "=== COMPLETE SUMMARY ===" >> "$CSV_FILE"
echo "Total invoices processed,$processed_count," >> "$CSV_FILE"
echo "Valid orders found,$valid_orders," >> "$CSV_FILE"
echo "Valid amounts found,$valid_amounts," >> "$CSV_FILE"
echo "Duplicates moved,$moved_duplicates," >> "$CSV_FILE"
echo "Total amount,INR$total_amount_str," >> "$CSV_FILE"

# Final results
echo ""
echo "=== FINAL COMPLETE RESULTS ==="
echo "✅ Total invoices processed: $processed_count"
echo "✅ Valid orders found: $valid_orders"
echo "✅ Valid amounts found: $valid_amounts"
echo "✅ Duplicates moved: $moved_duplicates"
echo "✅ Total amount: INR$total_amount_str"
echo ""
echo "📄 Complete CSV: $CSV_FILE"
echo ""

# Show sample results
echo "Sample entries with both order and amount:"
grep -v "NOT_FOUND\|0.00\|filename\|SUMMARY" "$CSV_FILE" | grep -v "^$" | head -5

echo ""
echo "Files with orders but no amounts:"
grep -v "NOT_FOUND\|filename\|SUMMARY" "$CSV_FILE" | grep "0.00" | wc -l | xargs echo "Count:"

echo ""
echo "Files with amounts but no orders:"
grep "NOT_FOUND" "$CSV_FILE" | grep -v "0.00\|SUMMARY" | wc -l | xargs echo "Count:"

# Cleanup
rm -rf "$TEMP_DIR"