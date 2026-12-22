
import pytesseract
from PIL import Image
from pathlib import Path

# Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

print("Tesseract version:")
print(pytesseract.get_tesseract_version())

# Locate the project directory
project_folder = Path(__file__).resolve().parent

# Search for the scanned invoice
files = list(
    project_folder.rglob("03_scanned_invoice.png")
)

if not files:
    print("Scanned invoice not found.")
    print("Please check the file name and location.")
    raise SystemExit(1)

if len(files) > 1:
    print("Multiple matching invoices found:")
    for file in files:
        print(file)
    raise SystemExit(1)

image_path = files[0]

print("\nInvoice found:")
print(image_path)

# Open the scanned invoice
with Image.open(image_path) as image:

    # Extract text using OCR
    extracted_text = pytesseract.image_to_string(
        image,
        lang="eng"
    )

print("\n" + "=" * 50)
print("EXTRACTED INVOICE TEXT")
print("=" * 50)

print(extracted_text)

print("=" * 50)
print("OCR extraction test completed.")
