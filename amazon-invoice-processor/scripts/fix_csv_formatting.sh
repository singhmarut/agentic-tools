#!/bin/bash

INPUT_CSV="$HOME/Downloads/amazon_invoice_with_table_amounts.csv"
FIXED_CSV="$HOME/Downloads/amazon_invoices_CLEAN_FIXED.csv"

echo "=== Fixing CSV Formatting Issues ==="
echo ""
echo "Input CSV: $INPUT_CSV"
echo "Output CSV: $FIXED_CSV"
echo ""

# Create header
echo "filename,order_number,amount,amount_source,order_type" > "$FIXED_CSV"

# Read the input CSV and fix formatting issues
temp_file="/tmp/csv_processing.txt"
grep -v "filename,order_number" "$INPUT_CSV" > "$temp_file"

echo "Processing and consolidating split rows..."

current_filename=""
current_order=""
current_amount=""
current_source=""
line_count=0

while IFS=',' read -r field1 field2 field3 field4; do
    ((line_count++))

    # Skip empty lines and summary sections
    [[ -z "$field1" ]] && continue
    [[ "$field1" == "==="* ]] && continue
    [[ "$field1" =~ "Total invoices" ]] && continue
    [[ "$field1" =~ "Valid" ]] && continue

    # Check if this is a filename row (has .pdf extension)
    if [[ "$field1" == *.pdf ]]; then
        # If we have a previous complete entry, write it
        if [[ -n "$current_filename" && -n "$current_amount" ]]; then
            # Classify order type
            if [[ "$current_order" == 404-* ]]; then
                order_type="Amazon_Physical"
            elif [[ "$current_order" == 406-* ]]; then
                order_type="Amazon_International"
            elif [[ "$current_order" == D01-* ]]; then
                order_type="Amazon_Digital"
            else
                order_type="Unknown"
            fi
            echo "$current_filename,$current_order,$current_amount,$current_source,$order_type" >> "$FIXED_CSV"
        fi

        # Start new entry
        current_filename="$field1"
        current_order="$field2"
        current_amount="$field3"
        current_source="$field4"

        # If this row is complete (has amount), we don't need to wait for next row
        if [[ -n "$current_amount" && "$current_amount" != "" ]]; then
            # Complete entry - classify and write
            if [[ "$current_order" == 404-* ]]; then
                order_type="Amazon_Physical"
            elif [[ "$current_order" == 406-* ]]; then
                order_type="Amazon_International"
            elif [[ "$current_order" == D01-* ]]; then
                order_type="Amazon_Digital"
            else
                order_type="Unknown"
            fi
            echo "$current_filename,$current_order,$current_amount,$current_source,$order_type" >> "$FIXED_CSV"

            # Reset for next entry
            current_filename=""
            current_order=""
            current_amount=""
            current_source=""
        fi
    else
        # This might be a continuation row with order number and amount
        if [[ -n "$current_filename" && -z "$current_amount" ]]; then
            # This should be the amount row for the previous filename
            if [[ "$field1" == "$current_order" ]]; then
                # This is the continuation with the same order number
                current_amount="$field2"
                current_source="$field3"

                # Now we have complete info, write the entry
                if [[ "$current_order" == 404-* ]]; then
                    order_type="Amazon_Physical"
                elif [[ "$current_order" == 406-* ]]; then
                    order_type="Amazon_International"
                elif [[ "$current_order" == D01-* ]]; then
                    order_type="Amazon_Digital"
                else
                    order_type="Unknown"
                fi
                echo "$current_filename,$current_order,$current_amount,$current_source,$order_type" >> "$FIXED_CSV"

                # Reset for next entry
                current_filename=""
                current_order=""
                current_amount=""
                current_source=""
            fi
        fi
    fi
done < "$temp_file"

# Handle last entry if exists
if [[ -n "$current_filename" && -n "$current_amount" ]]; then
    if [[ "$current_order" == 404-* ]]; then
        order_type="Amazon_Physical"
    elif [[ "$current_order" == 406-* ]]; then
        order_type="Amazon_International"
    elif [[ "$current_order" == D01-* ]]; then
        order_type="Amazon_Digital"
    else
        order_type="Unknown"
    fi
    echo "$current_filename,$current_order,$current_amount,$current_source,$order_type" >> "$FIXED_CSV"
fi

# Calculate summary statistics
total_entries=$(grep -c "\.pdf," "$FIXED_CSV")
total_404=$(grep -c "Amazon_Physical" "$FIXED_CSV")
total_406=$(grep -c "Amazon_International" "$FIXED_CSV")
total_d01=$(grep -c "Amazon_Digital" "$FIXED_CSV")
total_amount=$(grep "\.pdf," "$FIXED_CSV" | cut -d',' -f3 | grep -v "0.00" | paste -sd+ | bc)
entries_with_amounts=$(grep "\.pdf," "$FIXED_CSV" | cut -d',' -f3 | grep -cv "0.00")

# Add summary to CSV
cat << EOF >> "$FIXED_CSV"

=== CLEAN CSV SUMMARY ===
Total entries,$total_entries,properly formatted rows
Amazon Physical (404-xxx),$total_404,traditional orders
Amazon International (406-xxx),$total_406,international orders
Amazon Digital (D01-xxx),$total_d01,digital content orders
Entries with amounts,$entries_with_amounts,invoices
Total amount,₹$total_amount,corrected total
EOF

echo "✅ CSV formatting fixed!"
echo ""
echo "📊 **SUMMARY**:"
echo "  • Total entries: $total_entries (properly formatted)"
echo "  • Amazon Physical: $total_404"
echo "  • Amazon International: $total_406"
echo "  • Amazon Digital: $total_d01"
echo "  • Entries with amounts: $entries_with_amounts"
echo "  • Total amount: ₹$total_amount"
echo ""
echo "📄 Fixed CSV saved to: $FIXED_CSV"
echo ""
echo "Sample of fixed entries:"
head -10 "$FIXED_CSV"

# Cleanup
rm -f "$temp_file"