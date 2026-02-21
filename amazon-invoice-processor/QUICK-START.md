# 🚀 Quick Start Guide

## ⚡ **Run in 30 Seconds**

1. **Navigate to the processor**:
   ```bash
   cd ~/Downloads/amazon-invoice-processor
   ```

2. **Test the system**:
   ```bash
   ./test.sh
   ```

3. **Process your invoices**:
   ```bash
   ./main.sh
   ```

That's it! 🎉

## 📍 **What Happens**

The processor will:
1. ✅ Find all PDF files in `~/Downloads/Invoices/`
2. ✅ Extract order numbers (404-xxx-xxx, 406-xxx-xxx, D01-xxx-xxx)
3. ✅ Extract amounts from tables and modern formats
4. ✅ Detect and move duplicates to `output/duplicates/`
5. ✅ Generate `output/amazon_invoices_final.csv`

## 📋 **Results**

After processing, you'll find:
- **`output/amazon_invoices_final.csv`** - Your organized invoice data
- **`output/processing_log.txt`** - Detailed processing log
- **`output/duplicates/`** - Any duplicate invoices found

## ⚙️  **Custom Usage**

```bash
# Process from different folder
./main.sh ~/Documents/MyInvoices

# Save results elsewhere
./main.sh -o ~/MyResults

# Clean previous results first
./main.sh --clean

# Show help for all options
./main.sh --help
```

## 🎯 **Perfect For**

- ✅ Amazon invoice organization
- ✅ Tax preparation and expense tracking
- ✅ Financial record keeping
- ✅ Duplicate invoice detection
- ✅ Order number extraction for returns/support

## 🆘 **Need Help?**

1. Run `./test.sh` to check system readiness
2. Check `README.md` for full documentation
3. Look at `output/processing_log.txt` for processing details

---
**Happy invoice processing! 🧾✨**