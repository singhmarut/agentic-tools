#!/bin/bash

INVOICE_DIR="$HOME/Downloads/Invoices"
DUPLICATE_DIR="$HOME/Downloads/Invoices/duplicates"
FINAL_CSV="$HOME/Downloads/amazon_invoices_summary_final.csv"

echo "=== Creating Clean Final Summary ==="

# Create clean CSV header
echo "filename,order_number,amount,order_type" > "$FINAL_CSV"

total_amount=0
count_with_amounts=0
count_404_orders=0
count_406_orders=0
count_d01_orders=0

echo "Processing remaining files for final summary..."

for pdf_file in "$INVOICE_DIR"/*.pdf; do
    [ ! -f "$pdf_file" ] && continue

    filename=$(basename "$pdf_file")

    # Extract text
    text=$(pdftotext "$pdf_file" - 2>/dev/null)

    # Find order number
    order_number=""
    order_type=""

    # Pattern 1: Order Number: 404-7343029-8851503
    order_number=$(echo "$text" | grep -o "Order Number: [0-9]\{3\}-[0-9]\{7\}-[0-9]\{7\}" | sed 's/Order Number: //')
    if [ -n "$order_number" ]; then
        if [[ "$order_number" == 404-* ]]; then
            order_type="Amazon_404"
            ((count_404_orders++))
        elif [[ "$order_number" == 406-* ]]; then
            order_type="Amazon_406"
            ((count_406_orders++))
        fi
    fi

    # Pattern 2: Order # followed by D01 format
    if [ -z "$order_number" ]; then
        line_num=$(echo "$text" | grep -n "Order #$" | cut -d: -f1)
        if [ -n "$line_num" ]; then
            order_number=$(echo "$text" | sed -n "$((line_num+1)),$((line_num+3))p" | grep -o "[A-Z][0-9]\{2\}-[0-9]\{7\}-[0-9]\{7\}" | head -1)
            if [ -n "$order_number" ]; then
                order_type="Digital_D01"
                ((count_d01_orders++))
            fi
        fi
    fi

    # Find amount
    amount=""
    if echo "$text" | grep -q "Invoice total"; then
        invoice_section=$(echo "$text" | grep -A10 -B5 "Invoice total")
        amount=$(echo "$invoice_section" | grep -o "INR[0-9,]\+\.[0-9]\+" | head -1 | sed 's/INR//' | sed 's/,//g')
    fi

    # Defaults
    [ -z "$order_number" ] && order_number="NOT_FOUND" && order_type="UNKNOWN"
    [ -z "$amount" ] && amount="0.00"

    # Add to CSV
    echo "$filename,$order_number,$amount,$order_type" >> "$FINAL_CSV"

    # Calculate total
    if [ "$amount" != "0.00" ]; then
        total_amount=$(echo "$total_amount + $amount" | bc)
        ((count_with_amounts++))
    fi
done

# Add summary section
cat << EOF >> "$FINAL_CSV"

=== FINAL PROCESSING SUMMARY ===
Total remaining invoices,$(ls "$INVOICE_DIR"/*.pdf | wc -l),files
Orders with 404 format,$count_404_orders,Amazon traditional
Orders with 406 format,$count_406_orders,Amazon international
Orders with D01 format,$count_d01_orders,Digital/Kindle
Invoices with amounts,$count_with_amounts,files
Total invoice amount,INR$total_amount,
Duplicate invoices moved,$(ls "$DUPLICATE_DIR"/*.pdf 2>/dev/null | wc -l),to duplicates folder

ORDER TYPES EXPLAINED:
Amazon_404: Physical products (books electronics etc.)
Amazon_406: International or special orders
Digital_D01: Digital products (Kindle books apps etc.)
EOF

# Display results
echo ""
echo "=== 🎉 FINAL COMPLETE RESULTS ==="
echo "📊 **SUMMARY**:"
echo "  • Remaining invoices: $(ls "$INVOICE_DIR"/*.pdf | wc -l)"
echo "  • Amazon 404 orders: $count_404_orders"
echo "  • Amazon 406 orders: $count_406_orders"
echo "  • Digital D01 orders: $count_d01_orders"
echo "  • Invoices with amounts: $count_with_amounts"
echo "  • **Total amount: INR$total_amount**"
echo "  • Duplicates moved: $(ls "$DUPLICATE_DIR"/*.pdf 2>/dev/null | wc -l)"
echo ""
echo "📁 **FILES GENERATED**:"
echo "  • Main CSV: $FINAL_CSV"
echo "  • Duplicates folder: $DUPLICATE_DIR"
echo ""
echo "📋 **SAMPLE DATA** (first 10 entries with amounts):"
grep -v "0.00\|filename\|SUMMARY\|EXPLAINED" "$FINAL_CSV" | grep -v "^$" | head -10

echo ""
echo "🔄 **DUPLICATE ORDERS MOVED**:"
echo "$(ls "$DUPLICATE_DIR"/*.pdf 2>/dev/null | wc -l) files moved to prevent double-counting"