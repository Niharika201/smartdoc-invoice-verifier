
from datetime import date
from decimal import Decimal, InvalidOperation

TOLERANCE = Decimal("0.01")


def parse_number(value):

    if value is None or isinstance(value, bool):
        return None

    try:
        number = Decimal(str(value))

        if not number.is_finite():
            return None

        return number

    except (InvalidOperation, ValueError, TypeError):
        return None


def validate_invoice(data):

    issues = []

    # 1. Check mandatory text fields
    required_fields = {
        "vendor_name": "Vendor name",
        "invoice_number": "Invoice number",
        "invoice_date": "Invoice date",
        "currency": "Currency"
    }

    for field, label in required_fields.items():

        value = data.get(field)

        if not isinstance(value, str) or not value.strip():
            issues.append(f"{label} is missing or invalid.")

    # 2. Validate dates
    invoice_date = None
    due_date = None

    try:
        invoice_date = date.fromisoformat(
            data.get("invoice_date") or ""
        )

    except (ValueError, TypeError):
        issues.append("Invoice date is invalid.")

    try:
        due_date = date.fromisoformat(
            data.get("due_date") or ""
        )

    except (ValueError, TypeError):
        issues.append("Due date is missing or invalid.")

    if invoice_date and due_date:

        if due_date < invoice_date:
            issues.append(
                "Due date is earlier than invoice date."
            )

    # 3. Validate currency
    currency = data.get("currency")

    if currency != "GBP":
        issues.append(
            "Currency is missing or unsupported. "
            "This prototype supports GBP only."
        )

    # 4. Validate line items
    line_items = data.get("line_items")
    calculated_subtotal = Decimal("0")
    all_amounts_valid = True

    if not isinstance(line_items, list) or not line_items:

        issues.append("No valid line items found.")
        all_amounts_valid = False
        line_items = []

    for index, item in enumerate(line_items, start=1):

        if not isinstance(item, dict):

            issues.append(
                f"Line item {index} has an invalid format."
            )

            all_amounts_valid = False
            continue

        description = item.get("description")

        if (
            not isinstance(description, str)
            or not description.strip()
        ):
            issues.append(
                f"Line item {index}: Missing description."
            )

        quantity = parse_number(item.get("quantity"))
        unit_price = parse_number(item.get("unit_price"))
        amount = parse_number(item.get("amount"))

        if (
            quantity is None
            or unit_price is None
            or amount is None
        ):

            issues.append(
                f"Line item {index}: "
                "Missing or invalid numeric values."
            )

            all_amounts_valid = False
            continue

        if quantity <= 0 or unit_price < 0 or amount < 0:

            issues.append(
                f"Line item {index}: Invalid quantity "
                "or negative monetary value."
            )

        expected_amount = quantity * unit_price

        if abs(expected_amount - amount) > TOLERANCE:

            issues.append(
                f"Line item {index}: Amount mismatch. "
                f"Expected {expected_amount:.2f}, "
                f"found {amount:.2f}."
            )

        calculated_subtotal += amount

    # 5. Validate invoice totals
    subtotal = parse_number(data.get("subtotal"))
    tax = parse_number(data.get("tax"))
    total = parse_number(data.get("total"))

    monetary_fields = {
        "Subtotal": subtotal,
        "Tax": tax,
        "Grand total": total
    }

    for label, value in monetary_fields.items():

        if value is None:
            issues.append(
                f"{label} is missing or invalid."
            )

        elif value < 0:
            issues.append(
                f"{label} cannot be negative."
            )

    # Check sum of line items against subtotal
    if subtotal is not None and all_amounts_valid:

        if abs(calculated_subtotal - subtotal) > TOLERANCE:

            issues.append(
                "Subtotal mismatch. "
                f"Expected {calculated_subtotal:.2f}, "
                f"found {subtotal:.2f}."
            )

    # Check subtotal + tax against grand total
    if (
        subtotal is not None
        and tax is not None
        and total is not None
    ):

        expected_total = subtotal + tax

        if abs(expected_total - total) > TOLERANCE:

            issues.append(
                "Grand total mismatch. "
                f"Expected {expected_total:.2f}, "
                f"found {total:.2f}."
            )

    # 6. Include AI extraction warnings
    warnings = data.get("extraction_warnings")

    if not isinstance(warnings, list):

        issues.append(
            "Extraction warnings are missing or invalid."
        )

    else:

        for warning in warnings:

            issues.append(
                f"AI extraction warning: {warning}"
            )

    # 7. Determine final validation status
    if issues:
        status = "NEEDS_REVIEW"
    else:
        status = "VALIDATION_PASSED"

    return {
        "status": status,
        "issues": issues,
        "issue_count": len(issues)
    }
