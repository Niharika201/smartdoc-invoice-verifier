
import re
import pymupdf
import os
import shutil
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps
import pytesseract


def find_field(text, pattern):

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.MULTILINE
    )

    if match:
        return match.group(1).strip()

    return None


def parse_amount(value):

    if value is None:
        return None

    try:
        return float(
            value.replace("£", "")
            .replace(",", "")
            .strip()
        )

    except ValueError:
        return None


def parse_invoice_text(text):

    warnings = []

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # Extract vendor name
    vendor_name = find_field(
        text,
        r"^(?:Vendor|Supplier|From):[ \t]*(.+)$"
    )

    if vendor_name is None:
        # A supplier name may appear immediately before its descriptor.
        for index, line in enumerate(lines):
            if line.lower().startswith("fictional supplier") and index:
                candidate = lines[index - 1]
                if candidate.upper().startswith("INVOICE") and index >= 2:
                    candidate = lines[index - 2]
                if not candidate.upper().startswith("INVOICE"):
                    vendor_name = candidate
                break
        if vendor_name is None:
            for index, line in enumerate(lines[:-1]):
                if line.upper() == "INVOICE":
                    candidate = lines[index + 1]
                    if not candidate.lower().startswith(("bill to", "invoice", "currency", "fictional supplier")):
                        vendor_name = candidate
                    break

    # Extract invoice details
    invoice_number = find_field(
        text,
        r"^(?:Invoice number|Invoice no\.?|Invoice #)"
        r"[ \t]*:?[ \t]*([A-Za-z0-9/-]+)[ \t]*$"
    )

    invoice_date = find_field(
        text,
        r"^Invoice date:[ \t]*(\d{4}-\d{2}-\d{2})"
    )

    due_date = find_field(
        text,
        r"^(?:Payment due|Due date):"
        r"[ \t]*(\d{4}-\d{2}-\d{2})"
    )

    currency = find_field(
        text,
        r"^Currency:[ \t]*([A-Z]{3})"
    )

    # Extract printed totals
    subtotal = parse_amount(
        find_field(
            text,
            r"^Subtotal:[ \t]*(£?[\d,.]+)"
        )
    )

    tax = parse_amount(
        find_field(
            text,
            r"^(?:VAT|Tax)(?:[ \t]*\([^)]*\))?"
            r":[ \t]*(£?[\d,.]+)"
        )
    )

    total = parse_amount(
        find_field(
            text,
            r"^(?:Total payable|Grand total|"
            r"Amount due|Total):[ \t]*(£?[\d,.]+)"
        )
    )

    # Parse both OCR rows and sequential PDF table cells.
    line_items = []
    number = r"£?\s*\d[\d,]*(?:\.\d+)?"
    row_pattern = re.compile(
        rf"^(.+?)\s+({number})\s+({number})\s+({number})$"
    )
    numeric = re.compile(rf"^{number}$")
    in_table = False
    i = 0
    while i < len(lines):
        line = lines[i]
        lower = line.lower()
        if lower.startswith(("subtotal:", "vat", "tax:", "total payable", "grand total", "amount due", "total:", "continued on", "invoice —", "invoice -")):
            in_table = False
            i += 1
            continue
        if lower == "amount" or ("amount" in lower and ("qty" in lower or "quantity" in lower or "description" in lower or "aty" in lower)):
            in_table = True
            i += 1
            continue
        if lower.startswith(("bill to:", "currency:", "invoice", "payment due", "due date", "fictional supplier", "synthetic test")):
            i += 1
            continue
        match = row_pattern.fullmatch(line)
        if match and not numeric.fullmatch(match.group(1)):
            description, qty, price, amount = match.groups()
            line_items.append(dict(description=description, quantity=parse_amount(qty), unit_price=parse_amount(price), amount=parse_amount(amount)))
            i += 1
            continue
        if in_table and i + 3 < len(lines) and not numeric.fullmatch(line) and all(numeric.fullmatch(v) for v in lines[i+1:i+4]):
            qty, price, amount = map(parse_amount, lines[i+1:i+4])
            line_items.append(dict(description=line, quantity=qty, unit_price=price, amount=amount))
            i += 4
            continue
        if in_table:
            warnings.append(f"Unable to read line item: {line}")
        i += 1

    # Build structured invoice data
    data = {
        "vendor_name": vendor_name,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "currency": currency,
        "line_items": line_items,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "extraction_warnings": warnings,
        "extraction_method": "Local PDF extraction"
    }

    # Report missing information
    required_fields = [
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "due_date",
        "currency",
        "subtotal",
        "tax",
        "total"
    ]

    for field in required_fields:

        if data[field] is None:

            warnings.append(
                f"Unable to extract {field}."
            )

    if not line_items:
        warnings.append("No line items extracted.")

    return data


def ocr_text(image):
    # Prefer PATH or an environment override for cloud deployment.
    command = os.getenv("TESSERACT_CMD") or shutil.which("tesseract")
    windows_path = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
    if not command and windows_path.is_file():
        command = str(windows_path)
    if not command:
        raise RuntimeError("Tesseract executable not found.")
    pytesseract.pytesseract.tesseract_cmd = command
    image = ImageOps.autocontrast(ImageOps.grayscale(ImageOps.exif_transpose(image)))
    if image.width < 1600:
        scale = 1600 / image.width
        image = image.resize((1600, round(image.height * scale)), Image.Resampling.LANCZOS)
    return pytesseract.image_to_string(image, lang="eng", timeout=30)


def extract_invoice_locally(file_bytes, mime_type):
    used_ocr = False
    if mime_type == "application/pdf":
        pages = []
        with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
            for page in document:
                text = page.get_text()
                if not text.strip():
                    pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
                    with Image.open(BytesIO(pix.tobytes("png"))) as image:
                        text = ocr_text(image)
                    used_ocr = True
                pages.append(text)
        text = "\n".join(pages)
    elif mime_type in ("image/png", "image/jpeg", "image/jpg"):
        with Image.open(BytesIO(file_bytes)) as image:
            text = ocr_text(image)
        used_ocr = True
    else:
        raise ValueError("Unsupported invoice format.")
    if not text.strip():
        raise ValueError("No readable invoice text found.")
    data = parse_invoice_text(text)
    data["extraction_method"] = "Local OCR fallback" if used_ocr else "Local PDF fallback"
    data["extraction_warnings"].append(
        "Local fallback extraction used. Manually verify all fields against the document."
    )
    if used_ocr:
        data["extraction_warnings"].append("OCR may misread characters or omit rows. Compare every field with the original image.")
    return data
