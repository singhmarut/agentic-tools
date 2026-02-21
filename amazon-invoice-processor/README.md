# 🏪 Amazon Invoice Processor

A comprehensive tool to extract order numbers and amounts from Amazon invoice PDFs, detect duplicates, and generate detailed CSV reports.

## 🚀 Quick Start

1. **Basic Usage** (processes invoices from `~/Downloads/Invoices/`):
   ```bash
   cd ~/Downloads/amazon-invoice-processor
   ./main.sh
   ```

2. **Custom Directory**:
   ```bash
   ./main.sh ~/Documents/MyInvoices
   ```

3. **With Options**:
   ```bash
   ./main.sh --clean -o ~/MyResults ~/Documents/Invoices
   ```

## 📋 Features

### 🔍 **Order Number Detection**
- **Traditional Amazon orders**: `404-7343029-8851503`
- **International orders**: `406-4639426-8793157`
- **Digital/Kindle orders**: `D01-3499768-8971836`

### 💰 **Amount Extraction**
- **Modern format**: `Invoice total INR242.90`
- **Table format**: Extracts from "Total Amount" columns
- **Legacy format**: Finds amounts near "TOTAL:" and signature sections

### 🔄 **Duplicate Handling**
- Automatically detects invoices with identical order numbers
- Moves duplicates to `output/duplicates/` folder
- Prevents double-counting in financial totals

### 📊 **Comprehensive Reporting**
- Detailed CSV with order classification
- Processing logs with extraction methods
- Financial summaries and statistics

## 🛠️ Installation & Dependencies

### **Required Dependencies**
```bash
# macOS (with Homebrew)
brew install poppler bc

# Ubuntu/Debian
sudo apt-get install poppler-utils bc

# CentOS/RHEL
sudo yum install poppler-utils bc
```

### **Verify Installation**
The script will automatically check dependencies when you run it.

## 📖 Usage Guide

### **Command Line Options**

```bash
./main.sh [options] [invoice_directory]
```

| Option | Description | Example |
|--------|-------------|---------|
| `-h, --help` | Show help message | `./main.sh --help` |
| `-v, --version` | Show version info | `./main.sh --version` |
| `-o, --output DIR` | Custom output directory | `./main.sh -o ~/Results` |
| `--clean` | Clean previous outputs | `./main.sh --clean` |
| `--no-duplicates` | Skip duplicate detection | `./main.sh --no-duplicates` |

### **Examples**

1. **Process default location**:
   ```bash
   ./main.sh
   ```

2. **Process custom directory**:
   ```bash
   ./main.sh ~/Documents/AmazonInvoices
   ```

3. **Clean and process with custom output**:
   ```bash
   ./main.sh --clean -o ~/InvoiceResults ~/Downloads/Invoices
   ```

4. **Process without duplicate detection**:
   ```bash
   ./main.sh --no-duplicates ~/Documents/Invoices
   ```

## 📁 Output Files

### **Generated Files**
```
output/
├── amazon_invoices_final.csv    # Complete processed data
├── processing_log.txt           # Detailed processing log
└── duplicates/                  # Duplicate invoices moved here
    ├── invoice_dup1.pdf
    └── invoice_dup2.pdf
```

### **CSV Structure**
The main output CSV contains:

| Column | Description | Example |
|--------|-------------|---------|
| `filename` | PDF filename | `invoice (1).pdf` |
| `order_number` | Amazon order number | `404-7343029-8851503` |
| `amount` | Invoice amount | `497.00` |
| `amount_source` | Extraction method | `table_column` |
| `order_type` | Order classification | `Amazon_Physical` |

### **Order Types**
- **`Amazon_Physical`**: Traditional Amazon orders (404-xxx-xxx)
- **`Amazon_International`**: International orders (406-xxx-xxx)
- **`Amazon_Digital`**: Digital/Kindle content (D01-xxx-xxx)

### **Extraction Methods**
- **`modern_format`**: Found "Invoice total INR" format
- **`table_column`**: Extracted from table Total Amount column
- **`table_total`**: Found in TOTAL: row
- **`words_section`**: Located near signature/words section
- **`not_found`**: Amount could not be extracted

## 🔧 Advanced Configuration

### **Customizing Input Sources**
You can process invoices from any directory:

```bash
# Different locations
./main.sh ~/Dropbox/Invoices
./main.sh /Volumes/USB/AmazonPDFs
./main.sh ../invoice-archive
```

### **Batch Processing Multiple Directories**
```bash
for dir in ~/Downloads/Invoices-*; do
    ./main.sh -o "results-$(basename "$dir")" "$dir"
done
```

## 🚨 Troubleshooting

### **Common Issues**

1. **"No PDF files found"**
   - Ensure the directory contains `.pdf` files
   - Check file permissions

2. **"pdftotext command not found"**
   - Install poppler-utils (see Installation section)

3. **"Permission denied"**
   - Make script executable: `chmod +x main.sh`

4. **"Amount extraction failed"**
   - Some older invoice formats may not be supported
   - Check `processing_log.txt` for details

### **Debug Mode**
For detailed debugging, check the processing log:
```bash
tail -f output/processing_log.txt
```

## 📊 Sample Results

### **Processing Summary**
```
=== PROCESSING COMPLETED ===
✅ Total processed: 41 invoices
✅ Orders found: 41
✅ Amounts found: 35
✅ Total amount: ₹30,030.10
✅ Duplicates moved: 12
```

### **Sample CSV Output**
```csv
filename,order_number,amount,amount_source,order_type
invoice (1).pdf,404-5123597-4424337,589.00,table_column,Amazon_Physical
invoice (15).pdf,D01-3499768-8971836,242.90,modern_format,Amazon_Digital
invoice (2)-1.pdf,406-4639426-8793157,549.00,table_column,Amazon_International
```

## 🤝 Contributing

This tool was developed to handle real-world Amazon invoice processing challenges. If you encounter invoice formats not supported, please share sample files (with sensitive data removed) for improvements.

## 📝 Version History

- **v1.0**: Initial release with comprehensive invoice processing
  - Multi-format order number detection
  - Advanced amount extraction
  - Duplicate detection and handling
  - Comprehensive CSV reporting

## 📞 Support

For issues or questions:
1. Check the `processing_log.txt` file
2. Verify all dependencies are installed
3. Ensure invoice PDFs are readable and not password-protected

---

**Happy invoice processing! 🧾✨**