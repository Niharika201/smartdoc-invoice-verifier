
from copy import deepcopy
from reviewer import review_invoice

invoice = {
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
    "extraction_warnings": [
        "Local fallback extraction used."
    ],
    "extraction_method": "Local PDF fallback"
}

# Test 1: Verify a correct fallback invoice
result = review_invoice(
    invoice,
    {},
    confirmed=True,
    review_note="All fields checked against test document."
)

assert result["validation"]["status"] == "VALIDATION_PASSED"

print("Test 1: Verified fallback invoice - PASS")

# Test 2: Preserve original warnings
assert result["invoice_data"]["review_details"][
    "acknowledged_warnings"
] == invoice["extraction_warnings"]

print("Test 2: Original warnings preserved - PASS")

# Test 3: Block an incorrect total
invalid = deepcopy(invoice)
invalid["total"] = 650

result = review_invoice(
    invalid,
    {},
    confirmed=True,
    review_note="Printed total checked."
)

assert result["validation"]["status"] == "NEEDS_REVIEW"

print("Test 3: Incorrect total remains blocked - PASS")

# Test 4: Correct a simulated extraction error
misread = deepcopy(invoice)
misread["invoice_number"] = "AOS-104Z"

result = review_invoice(
    misread,
    {"invoice_number": "AOS-1042"},
    confirmed=True,
    review_note="Corrected misread invoice number."
)

assert result["validation"]["status"] == "VALIDATION_PASSED"
assert len(result["changes"]) == 1

print("Test 4: Extraction correction recorded - PASS")

# Test 5: Block unconfirmed review
try:

    review_invoice(
        invoice,
        {},
        confirmed=False,
        review_note="Not verified."
    )

except ValueError:

    print("Test 5: Unconfirmed review blocked - PASS")

else:

    raise AssertionError("Unconfirmed review was allowed.")

# Test 6: Ensure original data is unchanged
assert invoice["extraction_warnings"] == [
    "Local fallback extraction used."
]

assert misread["invoice_number"] == "AOS-104Z"

print("Test 6: Original extraction preserved - PASS")

print("\nAll 6 review tests passed!")
