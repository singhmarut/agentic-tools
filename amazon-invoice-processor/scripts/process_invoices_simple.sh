#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
DUPLICATE_DIR="$HOME/Downloads/Invoices/duplicates"
CSV_FILE="$HOME/Downloads/amazon_invoice_summary.csv"
ORDERS_FILE="$HOME/Downloads/all_orders.txt"

# Create duplicates directory
mkdir -p "$DUPLICATE_DIR"

echo "=== Amazon Invoice Processing ==="
echo ""

# Step 1: Extract all order numbers and amounts
echo "Extracting order numbers and amounts from all PDFs..."

# Create CSV header
echo "filename,order_number,amount" > "$CSV_FILE"

# Extract data from all PDFs
> "$ORDERS_FILE"
count=0
total=$(ls "$INVOICE_DIR"/*.pdf 2>/dev/null | wc -l)

for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    ((count++))
    filename=$(basename "$pdf_file")
    echo "Processing ($count/$total): $filename"

    # Extract text
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Get order number
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')

    # Get amount - try multiple patterns
    amount=$(echo "$text" | grep -o "₹[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/₹//' | sed 's/,//g')

    if [ -z "$amount" ]; then
        amount=$(echo "$text" | grep -A2 "TOTAL:" | grep -o "[0-9]\+\.[0-9]\+" | head -1)
    fi

    # Set defaults
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00"

    # Save to file for duplicate checking
    echo "$order_number|$filename|$amount|$pdf_file" >> "$ORDERS_FILE"
done

echo ""
echo "Step 2: Finding and handling duplicates..."

# Find duplicates by order number
duplicate_orders=$(grep -v "NOT_FOUND" "$ORDERS_FILE" | cut -d'|' -f1 | sort | uniq -d)

moved_count=0
if [ -n "$duplicate_orders" ]; then
    echo "Found duplicate order numbers:"
    for order in $duplicate_orders; do
        echo "  Order: $order"

        # Get all files with this order number
        files_with_order=$(grep "^$order|" "$ORDERS_FILE")

        # Keep the first one, move the rest
        first_file=""
        while IFS='|' read -r ord filename amount filepath; do
            if [ -z "$first_file" ]; then
                first_file="$filename"
                echo "    Keeping: $filename"
            else
                echo "    Moving duplicate: $filename"
                mv "$filepath" "$DUPLICATE_DIR/"
                ((moved_count++))
            fi
        done <<< "$files_with_order"
    done
else
    echo "No duplicate order numbers found."
fi

echo ""
echo "Step 3: Creating final CSV..."

# Create final CSV with remaining files only
echo "filename,order_number,amount" > "$CSV_FILE"

total_amount=0
valid_count=0

while IFS='|' read -r order_number filename amount filepath; do
    # Only include if file still exists (wasn't moved to duplicates)
    if [ -f "$filepath" ]; then
        echo "$filename,$order_number,$amount" >> "$CSV_FILE"

        # Add to total if valid
        if [ "$order_number" != "NOT_FOUND" ] && [ "$amount" != "0.00" ]; then
            # Convert to integer cents for calculation
            amount_cents=$(echo "$amount * 100" | bc 2>/dev/null || echo "0")
            total_amount=$((total_amount + amount_cents))
            ((valid_count++))
        fi
    fi
done < "$ORDERS_FILE"

# Convert total back to rupees
total_rupees=$(echo "scale=2; $total_amount / 100" | bc 2>/dev/null || echo "0.00")

# Add summary
echo "" >> "$CSV_FILE"
echo "SUMMARY,Valid Orders: $valid_count,Total: ₹$total_rupees" >> "$CSV_FILE"

# Cleanup
rm "$ORDERS_FILE"

echo "=== FINAL SUMMARY ==="
echo "Total PDFs processed: $count"
echo "Duplicates moved: $moved_count"
echo "Valid orders: $valid_count"
echo "Total amount: ₹$total_rupees"
echo ""
echo "Results saved to: $CSV_FILE"
echo "Duplicates moved to: $DUPLICATE_DIR"
echo ""
echo "CSV Preview:"
head -15 "$CSV_FILE"