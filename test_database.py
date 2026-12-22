
import hashlib
import tempfile
from pathlib import Path
from copy import deepcopy

import database


def run_tests():

    # Use a temporary database so testing does not
    # affect actual application invoice history.

    with tempfile.TemporaryDirectory() as temp_dir:

        original_path = database.DB_PATH

        try:

            database.DB_PATH = (
                Path(temp_dir) / "test_invoices.db"
            )

            database.init_db()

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
                "extraction_warnings": []
            }

            file_hash = hashlib.sha256(
                b"sample invoice document"
            ).hexdigest()

            different_hash = hashlib.sha256(
                b"another invoice document"
            ).hexdigest()

            # Test 1: New invoice
            result = database.check_duplicate(
                invoice, file_hash
            )

            assert not result["is_duplicate"]
            print("Test 1: New invoice - PASS")

            # Test 2: Approve and save
            result = database.save_approved_invoice(
                invoice, file_hash
            )

            assert result["success"]
            print("Test 2: Save approved invoice - PASS")

            # Test 3: Identical file
            result = database.check_duplicate(
                invoice, file_hash
            )

            assert result["is_duplicate"]
            print("Test 3: Identical file detection - PASS")

            # Test 4: Same invoice, different file
            result = database.check_duplicate(
                invoice, different_hash
            )

            assert result["is_duplicate"]
            print("Test 4: Vendor and invoice match - PASS")

            # Test 5: Capitalization differences
            modified = deepcopy(invoice)

            modified["vendor_name"] = (
                "  ALDER OFFICE SUPPLIES  "
            )

            modified["invoice_number"] = "aos-1042"

            result = database.check_duplicate(
                modified, different_hash
            )

            assert result["is_duplicate"]
            print("Test 5: Normalized matching - PASS")

            # Test 6: Block duplicate approval
            result = database.save_approved_invoice(
                invoice, different_hash
            )

            assert not result["success"]
            print("Test 6: Block duplicate approval - PASS")

            # Test 7: Different invoice number
            new_invoice = deepcopy(invoice)

            new_invoice["invoice_number"] = "AOS-1043"

            result = database.check_duplicate(
                new_invoice, different_hash
            )

            assert not result["is_duplicate"]
            print("Test 7: Different invoice - PASS")

            # Test 8: Reject invalid invoice
            invalid_invoice = deepcopy(new_invoice)

            invalid_invoice["total"] = 900

            result = database.save_approved_invoice(
                invalid_invoice, different_hash
            )

            assert not result["success"]
            print("Test 8: Invalid invoice blocked - PASS")

            # Test 9: Verify invoice history
            history = database.get_invoice_history()

            assert len(history) == 1
            print("Test 9: Invoice history - PASS")

            print("\nAll 9 database tests passed!")

        finally:

            database.DB_PATH = original_path


if __name__ == "__main__":

    run_tests()
