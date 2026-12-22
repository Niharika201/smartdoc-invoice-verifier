
from copy import deepcopy
from validator import validate_invoice

# Previously extracted invoice data
clean_invoice = {
    "vendor_name": "Alder Office Supplies",
    "invoice_number": "AOS-1042",
    "invoice_date": "2026-12-10",
    "due_date": "2027-01-10",
    "currency": "GBP",
    "line_items": [
        {
            "description": "Office chair",
            "quantity": 5,
            "unit_price": 80,
            "amount": 400
        },
        {
            "description": "Desk lamp",
            "quantity": 4,
            "unit_price": 25,
            "amount": 100
        }
    ],
    "subtotal": 500,
    "tax": 100,
    "total": 600,
    "extraction_warnings": []
}

# Test 1: Correct invoice
incorrect_total = deepcopy(clean_invoice)
incorrect_total["total"] = 650

# Test 2: Missing invoice number
missing_number = deepcopy(clean_invoice)
missing_number["invoice_number"] = None

# Test 3: Incorrect line item calculation
incorrect_item = deepcopy(clean_invoice)
incorrect_item["line_items"][0]["amount"] = 450

# Test 4: Invalid due date
invalid_date = deepcopy(clean_invoice)
invalid_date["due_date"] = "2026-12-01"

# Test 5: AI extraction uncertainty
uncertain_invoice = deepcopy(clean_invoice)
uncertain_invoice["extraction_warnings"] = [
    "Invoice number is difficult to read."
]

test_cases = [
    ("Clean invoice", clean_invoice, "VALIDATION_PASSED"),
    ("Incorrect total", incorrect_total, "NEEDS_REVIEW"),
    ("Missing invoice number", missing_number, "NEEDS_REVIEW"),
    ("Incorrect line item", incorrect_item, "NEEDS_REVIEW"),
    ("Invalid due date", invalid_date, "NEEDS_REVIEW"),
    ("AI uncertainty", uncertain_invoice, "NEEDS_REVIEW")
]

passed = 0

for name, invoice, expected in test_cases:

    result = validate_invoice(invoice)

    success = result["status"] == expected

    print("\n" + "=" * 50)
    print("Test:", name)
    print("Expected:", expected)
    print("Actual:", result["status"])

    for issue in result["issues"]:
        print("Issue:", issue)

    if success:
        print("Result: PASS")
        passed += 1
    else:
        print("Result: FAIL")

print("\n" + "=" * 50)
print(f"Tests passed: {passed}/{len(test_cases)}")

assert passed == len(test_cases), "Some tests failed."
