# 🚀 Quick Access Guide

## 📍 **Current Location**
```bash
~/projects/agentic-tools/
```

## ⚡ **Quick Commands**

### **Amazon Invoice Processor**
```bash
# Navigate to tool
cd ~/projects/agentic-tools/amazon-invoice-processor

# Test system
./test.sh

# Process invoices (default location: ~/Downloads/Invoices/)
./main.sh

# Show all options
./main.sh --help
```

### **Add to PATH (Optional)**
Add this to your `~/.bashrc` or `~/.zshrc` for system-wide access:

```bash
# Agentic Tools
export PATH="$PATH:$HOME/projects/agentic-tools/amazon-invoice-processor"
```

Then you can run from anywhere:
```bash
main.sh  # Process invoices from anywhere
```

## 🛠️ **Tool Status**

| Tool | Status | Last Tested |
|------|--------|-------------|
| Amazon Invoice Processor | ✅ Ready | Working perfectly |

## 📁 **Directory Structure**
```
~/projects/agentic-tools/
├── README.md                    # This overview
├── QUICK-ACCESS.md             # This guide
└── amazon-invoice-processor/   # Invoice processing tool
    ├── main.sh                 # 🚀 Entry point
    ├── test.sh                 # ✅ System test
    ├── README.md               # Complete docs
    └── ...                     # Full tool structure
```

---
**Happy automating from the new location! 🎯**