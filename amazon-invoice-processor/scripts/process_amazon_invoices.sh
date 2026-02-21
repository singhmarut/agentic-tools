#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
DUPLICATE_DIR="$HOME/Downloads/Invoices/duplicates"
CSV_FILE="$HOME/Downloads/amazon_invoice_summary.csv"
TEMP_FILE="$HOME/Downloads/temp_orders.txt"

# Create duplicates directory if it doesn't exist
mkdir -p "$DUPLICATE_DIR"

echo "=== Amazon Invoice Processing Script ==="
echo "Processing invoices in: $INVOICE_DIR"
echo ""

# Step 1: Extract order numbers and amounts from all PDFs
echo "Step 1: Extracting order numbers and amounts..."
> "$TEMP_FILE"  # Clear temp file

count=0
total=$(ls "$INVOICE_DIR"/*.pdf 2>/dev/null | wc -l)

for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((count++))
    filename=$(basename "$pdf_file")
    echo "Processing ($count/$total): $filename"

    # Extract text from PDF
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Extract order number
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # Extract total amount (looking for patterns like ₹589.00 or similar)
    # Try different patterns for total amounts
    total_amount=$(echo "$text" | grep -o "₹[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/₹//' | sed 's/,//g')

    # If no rupee symbol, try looking for "TOTAL:" followed by amount
    if [ -z "$total_amount" ]; then
        total_amount=$(echo "$text" | grep -A1 "TOTAL:" | grep -o "[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/,//g')
    fi

    # If still no amount found, try other patterns
    if [ -z "$total_amount" ]; then
        total_amount=$(echo "$text" | grep -o "[0-9]\+\.[0-9]\+" | tail -1)
    fi

    # If no order number or amount found, mark as such
    if [ -z "$order_number" ]; then
        order_number="NOT_FOUND"
    fi

    if [ -z "$total_amount" ]; then
        total_amount="0.00"
    fi

    # Write to temp file: filename|order_number|amount|full_path
    echo "$filename|$order_number|$total_amount|$pdf_file" >> "$TEMP_FILE"
done

echo ""
echo "Step 2: Identifying and moving duplicates..."

# Step 2: Find duplicates and move them
declare -A order_count
declare -A first_occurrence

# First pass: count occurrences
while IFS='|' read -r filename order_number amount full_path; do
    if [ "$order_number" != "NOT_FOUND" ] && [ "$order_number" != "" ]; then
        ((order_count["$order_number"]++))
        if [ -z "${first_occurrence[$order_number]}" ]; then
            first_occurrence["$order_number"]="$filename"
        fi
    fi
done < "$TEMP_FILE"

# Second pass: move duplicates
moved_count=0
while IFS='|' read -r filename order_number amount full_path; do
    if [ "$order_number" != "NOT_FOUND" ] && [ "$order_number" != "" ] && [ "${order_count[$order_number]}" -gt 1 ]; then
        # This is a duplicate, but keep the first occurrence
        if [ "$filename" != "${first_occurrence[$order_number]}" ]; then
            echo "Moving duplicate: $filename (Order: $order_number)"
            mv "$full_path" "$DUPLICATE_DIR/"
            ((moved_count++))
        fi
    fi
done < "$TEMP_FILE"

echo "Moved $moved_count duplicate files to: $DUPLICATE_DIR"
echo ""

# Step 3: Create final CSV with remaining (non-duplicate) files
echo "Step 3: Creating final CSV..."

# CSV header
echo "filename,order_number,amount" > "$CSV_FILE"

total_sum=0
valid_orders=0

while IFS='|' read -r filename order_number amount full_path; do
    # Skip if file was moved to duplicates
    if [ ! -f "$full_path" ]; then
        continue
    fi

    # Add to CSV
    echo "$filename,$order_number,$amount" >> "$CSV_FILE"

    # Add to total if it's a valid amount and order
    if [ "$order_number" != "NOT_FOUND" ] && [ "$amount" != "0.00" ]; then
        total_sum=$(echo "$total_sum + $amount" | bc -l 2>/dev/null || echo "$total_sum")
        ((valid_orders++))
    fi
done < "$TEMP_FILE"

# Add summary row
echo "" >> "$CSV_FILE"
echo "SUMMARY,Total Orders: $valid_orders,Total Amount: ₹$total_sum" >> "$CSV_FILE"

# Clean up
rm "$TEMP_FILE"

echo "=== SUMMARY ==="
echo "Total PDFs processed: $count"
echo "Duplicates moved: $moved_count"
echo "Valid orders found: $valid_orders"
echo "Total amount: ₹$total_sum"
echo ""
echo "Final CSV created: $CSV_FILE"
echo "Duplicates moved to: $DUPLICATE_DIR"

# Show first few lines of the CSV
echo ""
echo "First few entries in CSV:"
head -10 "$CSV_FILE"