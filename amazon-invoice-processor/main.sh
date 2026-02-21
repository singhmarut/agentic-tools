#!/bin/bash

# Amazon Invoice Processor - Main Entry Point
# Author: Claude Code Assistant
# Description: Complete Amazon invoice processing pipeline

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Project paths
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS_DIR="$PROJECT_DIR/scripts"
OUTPUT_DIR="$PROJECT_DIR/output"
DOCS_DIR="$PROJECT_DIR/docs"

# Default input directory
DEFAULT_INPUT_DIR="$HOME/Downloads/Invoices"

# Function to print colored output
print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Function to show usage
show_usage() {
    cat << EOF
🏪 Amazon Invoice Processor

USAGE:
    ./main.sh [options] [invoice_directory]

ARGUMENTS:
    invoice_directory    Path to folder containing Amazon invoice PDFs
                        (default: $DEFAULT_INPUT_DIR)

OPTIONS:
    -h, --help          Show this help message
    -v, --version       Show version information
    -o, --output DIR    Specify output directory (default: $OUTPUT_DIR)
    --clean             Clean previous output files before processing
    --no-duplicates     Skip duplicate detection and handling

EXAMPLES:
    ./main.sh                                    # Process invoices from default location
    ./main.sh ~/Documents/MyInvoices            # Process from custom directory
    ./main.sh --clean ~/Downloads/Invoices      # Clean previous results and process
    ./main.sh -o ~/MyResults ~/MyInvoices       # Specify custom output directory

FEATURES:
    • Extracts order numbers (404-xxx-xxx and D01-xxx-xxx formats)
    • Handles both modern and table-format invoice amounts
    • Detects and moves duplicate invoices
    • Generates comprehensive CSV reports
    • Classifies orders by type (Physical/Digital/International)

OUTPUT FILES:
    • amazon_invoices_final.csv     - Complete processed invoice data
    • processing_log.txt            - Detailed processing log
    • duplicates/                   - Folder with duplicate invoices moved

EOF
}

# Function to check dependencies
check_dependencies() {
    print_info "Checking dependencies..."

    local missing_deps=()

    # Check for required commands
    command -v pdftotext >/dev/null 2>&1 || missing_deps+=("pdftotext (poppler-utils)")
    command -v bc >/dev/null 2>&1 || missing_deps+=("bc")
    command -v grep >/dev/null 2>&1 || missing_deps+=("grep")

    if [ ${#missing_deps[@]} -ne 0 ]; then
        print_error "Missing required dependencies:"
        for dep in "${missing_deps[@]}"; do
            echo "  - $dep"
        done
        echo ""
        print_info "Install missing dependencies:"
        echo "  macOS: brew install poppler bc"
        echo "  Ubuntu/Debian: sudo apt-get install poppler-utils bc"
        echo "  CentOS/RHEL: sudo yum install poppler-utils bc"
        exit 1
    fi

    print_success "All dependencies satisfied"
}

# Function to validate input directory
validate_input() {
    local input_dir="$1"

    if [ ! -d "$input_dir" ]; then
        print_error "Input directory does not exist: $input_dir"
        exit 1
    fi

    local pdf_count=$(find "$input_dir" -name "*.pdf" -type f | wc -l)

    if [ "$pdf_count" -eq 0 ]; then
        print_warning "No PDF files found in: $input_dir"
        print_info "Please ensure the directory contains Amazon invoice PDFs"
        exit 1
    fi

    print_success "Found $pdf_count PDF files to process"
}

# Function to clean previous outputs
clean_outputs() {
    print_info "Cleaning previous output files..."
    rm -f "$OUTPUT_DIR"/*.csv "$OUTPUT_DIR"/*.txt
    rm -rf "$OUTPUT_DIR"/duplicates
    print_success "Previous outputs cleaned"
}

# Function to create processing script
create_processor() {
    local processor_script="$OUTPUT_DIR/invoice_processor.sh"

    cat > "$processor_script" << 'EOF'
#!/bin/bash

# Amazon Invoice Processor Core Script
# Handles both modern and table format invoices

INVOICE_DIR="$1"
OUTPUT_DIR="$2"
FINAL_CSV="$OUTPUT_DIR/amazon_invoices_final.csv"
LOG_FILE="$OUTPUT_DIR/processing_log.txt"
DUPLICATE_DIR="$OUTPUT_DIR/duplicates"

# Create directories
mkdir -p "$OUTPUT_DIR" "$DUPLICATE_DIR"

# Start logging
exec 1> >(tee -a "$LOG_FILE")
exec 2> >(tee -a "$LOG_FILE" >&2)

echo "=== Amazon Invoice Processing Started ==="
echo "Time: $(date)"
echo "Input Directory: $INVOICE_DIR"
echo "Output Directory: $OUTPUT_DIR"
echo ""

# Create CSV header
echo "filename,order_number,amount,amount_source,order_type" > "$FINAL_CSV"

total_amount="0"
processed_count=0
valid_orders=0
valid_amounts=0
count_404=0
count_406=0
count_d01=0

# Process each PDF file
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
        total_line=$(echo "$text" | grep "TOTAL:")
        if [ -n "$total_line" ]; then
            amount=$(echo "$total_line" | grep -o "₹[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/₹//' | sed 's/,//g')
            if [ -n "$amount" ]; then
                amount_source="table_total"
            fi
        fi
    fi

    # Method 3: Table format - look in Total Amount column
    if [ -z "$amount" ]; then
        if echo "$text" | grep -q "Total.*Amount"; then
            amounts=$(echo "$text" | grep -o "₹[0-9,]\+\.[0-9]\+" | sed 's/₹//' | sed 's/,//g')
            if [ -n "$amounts" ]; then
                amount=$(echo "$amounts" | sort -nr | head -1)
                amount_source="table_column"
            fi
        fi
    fi

    # Method 4: Look for "Amount in Words" section
    if [ -z "$amount" ]; then
        words_section=$(echo "$text" | grep -B5 "Amount in Words")
        if [ -n "$words_section" ]; then
            amount=$(echo "$words_section" | grep -o "₹[0-9,]\+\.[0-9]\+" | tail -1 | sed 's/₹//' | sed 's/,//g')
            if [ -n "$amount" ]; then
                amount_source="words_section"
            fi
        fi
    fi

    # Set defaults and classify
    [ -z "$order_number" ] && order_number="NOT_FOUND"
    [ -z "$amount" ] && amount="0.00" && amount_source="not_found"

    # Classify order type
    order_type=""
    if [[ "$order_number" == 404-* ]]; then
        order_type="Amazon_Physical"
        ((count_404++))
    elif [[ "$order_number" == 406-* ]]; then
        order_type="Amazon_International"
        ((count_406++))
    elif [[ "$order_number" == D01-* ]]; then
        order_type="Amazon_Digital"
        ((count_d01++))
    else
        order_type="Unknown"
    fi

    # Add to CSV
    echo "$filename,$order_number,$amount,$amount_source,$order_type" >> "$FINAL_CSV"

    # Update counters
    if [ "$order_number" != "NOT_FOUND" ]; then
        ((valid_orders++))
        echo "  ✓ Order: $order_number"
    else
        echo "  ✗ No order found"
    fi

    if [ "$amount" != "0.00" ]; then
        ((valid_amounts++))
        total_amount=$(echo "$total_amount + $amount" | bc -l 2>/dev/null || echo "$total_amount")
        echo "    Amount: ₹$amount ($amount_source)"
    else
        echo "    No amount found"
    fi
done

# Handle duplicates (simplified version)
echo ""
echo "Checking for duplicate order numbers..."
duplicate_orders=$(grep -v "NOT_FOUND\|filename" "$FINAL_CSV" | cut -d',' -f2 | sort | uniq -d)
moved_duplicates=0

if [ -n "$duplicate_orders" ]; then
    echo "Found duplicate orders, moving extra copies to duplicates folder:"
    for dup_order in $duplicate_orders; do
        echo "  Duplicate order: $dup_order"
        files_with_order=$(grep ",$dup_order," "$FINAL_CSV" | cut -d',' -f1)
        first_file=""

        for file in $files_with_order; do
            if [ -z "$first_file" ]; then
                first_file="$file"
                echo "    Keeping: $file"
            else
                echo "    Moving: $file"
                if [ -f "$INVOICE_DIR/$file" ]; then
                    mv "$INVOICE_DIR/$file" "$DUPLICATE_DIR/" 2>/dev/null
                    ((moved_duplicates++))
                fi
            fi
        done
    done
fi

# Add summary to CSV
cat << SUMMARY >> "$FINAL_CSV"

=== PROCESSING SUMMARY ===
Total invoices processed,$processed_count,files
Valid order numbers,$valid_orders,found
Valid amounts,$valid_amounts,found
Total amount,₹$total_amount,
Amazon Physical (404-xxx),$count_404,orders
Amazon International (406-xxx),$count_406,orders
Amazon Digital (D01-xxx),$count_d01,orders
Duplicates moved,$moved_duplicates,files
Processing completed,$(date),timestamp
SUMMARY

echo ""
echo "=== PROCESSING COMPLETED ==="
echo "✅ Total processed: $processed_count invoices"
echo "✅ Orders found: $valid_orders"
echo "✅ Amounts found: $valid_amounts"
echo "✅ Total amount: ₹$total_amount"
echo "✅ Duplicates moved: $moved_duplicates"
echo ""
echo "📄 Results saved to: $FINAL_CSV"
echo "📂 Duplicates moved to: $DUPLICATE_DIR"
echo "📋 Processing log: $LOG_FILE"
EOF

    chmod +x "$processor_script"
    echo "$processor_script"
}

# Main processing function
process_invoices() {
    local input_dir="$1"
    local output_dir="$2"

    print_header "Processing Amazon Invoices"

    # Create and run processor
    local processor=$(create_processor)
    "$processor" "$input_dir" "$output_dir"

    # Show results
    if [ -f "$output_dir/amazon_invoices_final.csv" ]; then
        print_success "Processing completed successfully!"
        echo ""
        print_info "Generated files:"
        ls -la "$output_dir"/ | grep -E "\.(csv|txt)$" | while read -r line; do
            echo "  📄 $line"
        done

        if [ -d "$output_dir/duplicates" ] && [ "$(ls -A "$output_dir/duplicates" 2>/dev/null)" ]; then
            echo "  📂 duplicates/ ($(ls "$output_dir/duplicates" | wc -l) files)"
        fi

        echo ""
        print_info "Summary from CSV:"
        tail -10 "$output_dir/amazon_invoices_final.csv" | grep -E "(Total|Amazon|Duplicates)" | head -5
    else
        print_error "Processing failed - no output file generated"
        exit 1
    fi
}

# Main script logic
main() {
    local input_dir="$DEFAULT_INPUT_DIR"
    local output_dir="$OUTPUT_DIR"
    local clean_output=false
    local skip_duplicates=false

    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_usage
                exit 0
                ;;
            -v|--version)
                echo "Amazon Invoice Processor v1.0"
                echo "Created by Claude Code Assistant"
                exit 0
                ;;
            -o|--output)
                output_dir="$2"
                shift 2
                ;;
            --clean)
                clean_output=true
                shift
                ;;
            --no-duplicates)
                skip_duplicates=true
                shift
                ;;
            -*)
                print_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
            *)
                input_dir="$1"
                shift
                ;;
        esac
    done

    # Show banner
    print_header "🏪 Amazon Invoice Processor v1.0"

    # Check dependencies
    check_dependencies

    # Create output directory
    mkdir -p "$output_dir"

    # Clean if requested
    if [ "$clean_output" = true ]; then
        clean_outputs
    fi

    # Validate input
    validate_input "$input_dir"

    # Process invoices
    process_invoices "$input_dir" "$output_dir"

    print_success "All done! Check the output directory for results."
    print_info "Output directory: $output_dir"
}

# Run main function with all arguments
main "$@"