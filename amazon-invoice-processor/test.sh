#!/bin/bash

# Amazon Invoice Processor - Test Script
# Quick verification that everything is set up correctly

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🧪 Amazon Invoice Processor - Test Suite"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

test_passed=0
test_failed=0

# Test function
run_test() {
    local test_name="$1"
    local test_command="$2"

    echo -n "Testing $test_name... "

    if eval "$test_command" >/dev/null 2>&1; then
        echo -e "${GREEN}✅ PASS${NC}"
        ((test_passed++))
        return 0
    else
        echo -e "${RED}❌ FAIL${NC}"
        ((test_failed++))
        return 1
    fi
}

# Run tests
echo "🔍 Dependency Tests"
echo "-------------------"
run_test "pdftotext availability" "command -v pdftotext"
run_test "bc calculator" "command -v bc"
run_test "grep command" "command -v grep"
run_test "awk command" "command -v awk"
run_test "sed command" "command -v sed"

echo ""
echo "📁 File Structure Tests"
echo "-----------------------"
run_test "main.sh exists" "[ -f '$PROJECT_DIR/main.sh' ]"
run_test "main.sh executable" "[ -x '$PROJECT_DIR/main.sh' ]"
run_test "README.md exists" "[ -f '$PROJECT_DIR/README.md' ]"
run_test "config.env exists" "[ -f '$PROJECT_DIR/config.env' ]"
run_test "scripts directory" "[ -d '$PROJECT_DIR/scripts' ]"
run_test "output directory structure" "mkdir -p '$PROJECT_DIR/output'"

echo ""
echo "⚙️  Functionality Tests"
echo "----------------------"
run_test "main.sh help option" "'$PROJECT_DIR/main.sh' --help"
run_test "main.sh version option" "'$PROJECT_DIR/main.sh' --version"

# Create test PDF if possible
if command -v echo >/dev/null 2>&1; then
    TEST_DIR="$PROJECT_DIR/test-data"
    mkdir -p "$TEST_DIR"

    # Create a dummy PDF-like file (not a real PDF, just for testing file detection)
    echo "This is a test invoice file" > "$TEST_DIR/test-invoice.pdf"

    run_test "test data creation" "[ -f '$TEST_DIR/test-invoice.pdf' ]"

    # Clean up test file
    rm -rf "$TEST_DIR"
fi

echo ""
echo "📊 Test Results"
echo "==============="
echo -e "Tests passed: ${GREEN}$test_passed${NC}"
echo -e "Tests failed: ${RED}$test_failed${NC}"

if [ $test_failed -eq 0 ]; then
    echo ""
    echo -e "${GREEN}🎉 All tests passed! The system is ready to process invoices.${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Place your Amazon invoice PDFs in ~/Downloads/Invoices/"
    echo "2. Run: ./main.sh"
    echo "3. Check results in the output/ folder"
    exit 0
else
    echo ""
    echo -e "${RED}⚠️  Some tests failed. Please address the issues above.${NC}"
    echo ""
    echo "Common fixes:"
    if ! command -v pdftotext >/dev/null 2>&1; then
        echo "• Install poppler-utils: brew install poppler (macOS)"
    fi
    if [ ! -x "$PROJECT_DIR/main.sh" ]; then
        echo "• Make main.sh executable: chmod +x main.sh"
    fi
    exit 1
fi