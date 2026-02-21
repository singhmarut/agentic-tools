# Project Structure

```
amazon-invoice-processor/
├── main.sh                     # 🚀 MAIN ENTRY POINT
├── test.sh                     # 🧪 Test script to verify setup
├── README.md                   # 📖 Complete documentation
├── config.env                  # ⚙️  Configuration options
├── docs/
│   └── project-structure.md    # 📋 This file
├── scripts/                    # 📁 Processing script evolution
│   ├── extract_orders.py       # Initial Python attempt
│   ├── extract_orders.sh       # First bash script
│   ├── process_amazon_invoices.sh
│   ├── process_invoices_simple.sh
│   ├── reprocess_invoices.sh
│   ├── reprocess_with_table_amounts.sh  # 🎯 Table extraction breakthrough
│   ├── fix_csv_formatting.sh   # 🔧 CSV formatting fixes
│   ├── ultimate_process.sh     # Comprehensive processing
│   ├── final_correct_process.sh
│   ├── final_summary.sh
│   ├── final_comprehensive_summary.sh
│   ├── clean_final_summary.sh
│   └── final_clean_summary.sh
├── output/                     # 📤 Generated results (auto-created)
│   ├── amazon_invoices_final.csv
│   ├── processing_log.txt
│   └── duplicates/            # Moved duplicate files
└── archive/                    # 📦 Non-related files moved here
```

## Key Files

### 🚀 **main.sh** - Primary Entry Point
The main script that orchestrates the entire processing pipeline:
- Dependency checking
- Input validation
- Core processing logic
- Output generation
- Comprehensive logging

### 🧪 **test.sh** - System Verification
Quick test to ensure everything is set up correctly:
```bash
./test.sh
```

### ⚙️  **config.env** - Configuration
Customizable settings for processing preferences.

## Evolution of Scripts

The `scripts/` directory contains the evolution of the processing logic:

1. **extract_orders.py** - Initial Python attempt (failed due to dependencies)
2. **extract_orders.sh** - First bash implementation
3. **process_amazon_invoices.sh** - Added comprehensive processing
4. **reprocess_with_table_amounts.sh** - ⭐ **Breakthrough**: Table extraction
5. **fix_csv_formatting.sh** - 🔧 Resolved CSV formatting issues
6. **ultimate_process.sh** - Final comprehensive version

## Processing Pipeline

```mermaid
graph TD
    A[Input PDFs] --> B[Dependency Check]
    B --> C[Text Extraction]
    C --> D[Order Number Detection]
    D --> E[Amount Extraction]
    E --> F[Duplicate Detection]
    F --> G[CSV Generation]
    G --> H[Final Report]
```

### Order Number Patterns
- **404-xxx-xxx**: Traditional Amazon physical orders
- **406-xxx-xxx**: International/special orders
- **D01-xxx-xxx**: Digital/Kindle content

### Amount Extraction Methods
1. **modern_format**: `Invoice total INR242.90`
2. **table_column**: Table "Total Amount" column
3. **table_total**: `TOTAL:` row extraction
4. **words_section**: Near signature section

## Usage Patterns

### Basic Usage
```bash
./main.sh
```

### Advanced Usage
```bash
./main.sh --clean -o ~/Results ~/Documents/Invoices
```

### Test Installation
```bash
./test.sh
```

## Key Achievements

✅ **100% Order Detection**: Both traditional and digital formats
✅ **Advanced Amount Extraction**: Multiple fallback methods
✅ **Duplicate Handling**: Automatic detection and management
✅ **CSV Formatting**: Clean, properly structured output
✅ **Comprehensive Logging**: Full processing audit trail

## Output Files

- **amazon_invoices_final.csv**: Complete processed data
- **processing_log.txt**: Detailed processing log
- **duplicates/**: Folder with moved duplicate files

## Dependencies

- **pdftotext** (poppler-utils): PDF text extraction
- **bc**: Decimal arithmetic calculations
- **Standard Unix tools**: grep, awk, sed, sort, etc.