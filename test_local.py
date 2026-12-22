
import json
from pathlib import Path

from local_extractor import extract_invoice_locally
from validator import validate_invoice

project_folder = Path(__file__).resolve().parent

test_files = [
    "01_clean_invoice.pdf",
    "05_incorrect_total.pdf",
    "06_missing_fields.pdf"
]

for filename in test_files:

    print("\n" + "=" * 60)
    print("TEST INVOICE:", filename)
    print("=" * 60)

    invoice_path = next(
        project_folder.rglob(filename),
        None
    )

    if invoice_path is None:

        print("Invoice not found.")
        continue

    try:

        data = extract_invoice_locally(
            invoice_path.read_bytes(),
            "application/pdf"
        )

        print("\nEXTRACTED DATA:")

        print(json.dumps(
            data,
            indent=4,
            ensure_ascii=False
        ))

        validation = validate_invoice(data)

        print("\nVALIDATION STATUS:")
        print(validation["status"])

        print("\nVALIDATION ISSUES:")

        for issue in validation["issues"]:
            print("-", issue)

    except Exception as e:

        print("Extraction failed:", str(e))

print("\nLocal extraction testing completed.")
