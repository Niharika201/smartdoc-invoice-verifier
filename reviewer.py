
from copy import deepcopy
from datetime import datetime, timezone

from validator import validate_invoice


EDITABLE_FIELDS = [
    "vendor_name",
    "invoice_number",
    "invoice_date",
    "due_date",
    "currency",
    "line_items",
    "subtotal",
    "tax",
    "total"
]


def review_invoice(
    original_data,
    corrected_data,
    confirmed=False,
    review_note=""
):

    if not confirmed:

        raise ValueError(
            "Manual verification is required."
        )

    if not review_note.strip():

        raise ValueError(
            "A review note is required."
        )

    reviewed_data = deepcopy(original_data)

    changes = []

    # Apply corrections and record changes
    for field in EDITABLE_FIELDS:

        if field in corrected_data:

            old_value = original_data.get(field)
            new_value = corrected_data[field]

            if old_value != new_value:

                changes.append({
                    "field": field,
                    "original_value": deepcopy(old_value),
                    "corrected_value": deepcopy(new_value)
                })

            reviewed_data[field] = deepcopy(new_value)

    # Preserve original extraction warnings
    original_warnings = deepcopy(
        original_data.get("extraction_warnings", [])
    )

    # Warnings are acknowledged only after
    # explicit manual verification.
    reviewed_data["extraction_warnings"] = []

    # Preserve the original extraction for auditing
    reviewed_data["review_details"] = {
        "human_verified": True,
        "reviewed_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "review_note": review_note.strip(),
        "changes": changes,
        "acknowledged_warnings": original_warnings,
        "original_extraction": deepcopy(original_data)
    }

    # Run validation again after review
    validation = validate_invoice(reviewed_data)

    return {
        "invoice_data": reviewed_data,
        "validation": validation,
        "changes": changes
    }
