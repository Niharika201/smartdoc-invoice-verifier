Verification Log — SmartDoc Invoice Verifier

 1. Testing Objective

The objective of testing was to verify whether the application could extract invoice information, identify incorrect or missing data, detect duplicate invoices and prevent unsafe approvals.

Eight synthetic invoices covering different layouts, document quality and validation scenarios were used.

 2. Testing Environment

- Operating system: Windows
- Development environment: Visual Studio Code
- Programming language: Python
- User interface: Streamlit
- Primary extraction: Google Gemini AI
- Digital PDF fallback: PyMuPDF
- Image extraction fallback: Tesseract OCR
- Database: SQLite
- Testing date: 22 December 2026

 3. Invoice Test Summary

| Test | Invoice           | Final outcome          |
| 01   | Clean invoice     | Approved               |
| 02   | Different layout  | Corrected and approved |
| 03   | Scanned invoice   | Approved               |
| 04   | Duplicate invoice | Approval blocked       |
| 05   | Incorrect total   | Approval blocked       |
| 06   | Missing fields    | Approval blocked       |
| 07   | Blurry invoice    | Approval blocked       |
| 08   | Multipage invoice | Corrected and approved |

 4. Detailed Test Results

 Test 01 — Clean Invoice

File: 01_clean_invoice.pdf

Objective: Verify extraction and approval of a standard, mathematically correct invoice.

Extraction method: Local PDF fallback.

Observed result:The application extracted the vendor name, invoice number, dates, currency, line items and monetary totals.

- Vendor: Alder Office Supplies
- Invoice number: AOS-1042
- Subtotal: GBP 500.00
- VAT: GBP 100.00
- Total: GBP 600.00

What went wrong: Gemini API availability and quota issues prevented reliable AI extraction. The local PDF fallback was used instead.

How I checked it: Compared the extracted information with the original invoice and verified the arithmetic.

Final outcome: Approved after human verification and saved to invoice history.

 Test 02 — Different Invoice Layout

File: 02_different_layout.pdf

Objective: Verify extraction from an invoice with a different supplier layout.

Extraction method: Local PDF fallback.

What went wrong:The extractor failed to identify the vendor name, Brookfield IT Services.

The validator detected the missing vendor name and prevented approval.

How I checked it: Compared the extracted information with the original invoice, manually entered the correct vendor name and verified the remaining fields and calculations.

- Invoice number: BIT-209
- Subtotal: GBP 430.00
- VAT: GBP 86.00
- Total: GBP 516.00

Final outcome: Successfully revalidated and approved after manual correction.

 Test 03 — Scanned Invoice

File:03_scanned_invoice.png

Objective: Verify extraction from an image-based invoice without embedded PDF text.

Extraction method: Local Tesseract OCR fallback.

Observed result: OCR recovered invoice information and monetary values.

- Cleaning kit: 8 × GBP 15.00 = GBP 120.00
- Floor detergent: 6 × GBP 12.00 = GBP 72.00
- Subtotal: GBP 192.00
- VAT: GBP 38.40
- Total: GBP 230.40

What went wrong: During standalone OCR testing, some table headings were incorrectly recognized.

How I checked it: Compared the extracted information with the original scanned invoice and checked the monetary calculations.

Final outcome: Approved following human verification.

Test 04 — Duplicate Invoice

File: 04_duplicate_invoice.pdf

Objective: Prevent the same invoice from being approved twice.

Observed result: The application detected that the document matched an already approved invoice, AOS-1042.

What went wrong:No unexpected behaviour was observed in this test.

How I checked it: Uploaded the duplicate after approving the original invoice and checked that the extraction and approval workflow was blocked.

Final outcome: Duplicate detected and approval blocked.

Test 05 — Incorrect Invoice Total

File: 05_incorrect_total.pdf

Objective: Verify that mathematically inconsistent invoices cannot be approved.

Extraction method: Local PDF fallback.

Observed result:

- Subtotal: GBP 250.00
- VAT: GBP 50.00
- Expected total: GBP 300.00
- Printed total: GBP 320.00
- Difference: GBP 20.00

What went wrong: The supplier document contained an incorrect grand total. This was a genuine invoice error rather than an extraction error.

How I checked it: Independently calculated the expected total and compared it with the printed invoice total.

The original supplier values were preserved instead of changing them to bypass validation.

Final outcome: Validation failed and approval was blocked.

Test 06 — Missing Invoice Fields

File: 06_missing_fields.pdf

Objective: Verify that an invoice with missing mandatory information cannot be approved.

Extraction method: Local PDF fallback.

What went wrong: The invoice number was missing from the supplier document.

How I checked it: Compared the extracted information with the original invoice and confirmed that the missing invoice number should not be fabricated.

Final outcome: Validation failed and approval was blocked.

Test 07 — Blurry Invoice

File: 07_blurry_invoice.jpg

Objective: Verify safe handling of a poor-quality invoice image.

Extraction method: Local Tesseract OCR fallback.

Observed result:The extractor recovered the vendor name, Fern Electrical, but failed to reliably extract most other fields.

What went wrong:

- Invoice number was not extracted.
- Invoice dates were not extracted.
- Currency was not extracted.
- Line items were not extracted.
- Monetary totals were not extracted.

How I checked it: Compared the incomplete extraction with the original image and checked that missing information prevented approval.

Final outcome: Validation failed and approval was blocked.

Recommended action: Request a clearer invoice from the supplier.

Test 08 — Multipage Invoice

File: 08_multipage_invoice.pdf

Objective:Verify extraction of invoice information across multiple pages.

Extraction method:Local PDF fallback.

What went wrong:The initial extractor missed four line items from the second page and incorrectly interpreted some repeated headings and continuation text.

- Extracted line-item sum: GBP 410.00
- Printed subtotal: GBP 698.00
- Missing line-item value: GBP 288.00

The validator detected the subtotal mismatch.

How I checked it: Compared both original invoice pages with the extracted line items and manually added the four missing items:

| Description        |  Quantity  |  Unit price  |  Amount |
| Storage bin        | 6          | 15.00        | 90.00   |
| Warning sign       | 4          | 12.00        | 48.00   |
| Protective glasses | 10         | 8.00         | 80.00   |
| First aid kit      | 2          | 35.00        | 70.00   |

After correction:

- Subtotal: GBP 698.00
- VAT: GBP 139.60
- Total: GBP 837.60

Final outcome:Revalidated and approved after manual correction.

The extraction parser was subsequently improved to handle repeated page headers and different text structures. Complete automatic multipage extraction accuracy has not been established.

 5. Automated Regression Testing

The following automated tests were executed during development and repeated after the OCR integration.

| Test script           | Tests passed |
| test_validator.py     | 6/6          |
| test_database.py      | 9/9          |
| test_reviewer.py      | 6/6          |
| Total                 | 21/21        |

The local extraction test script also completed successfully. Successful script execution alone does not establish perfect extraction accuracy.

 6. Final Invoice History

| Invoice                   |    Approved amount    |
| Alder Office Supplies     |    GBP 600.00         |
| Brookfield IT Services    |    GBP 516.00         |
| Scanned invoice           |    GBP 230.40         |
| Grove Facilities          |    GBP 837.60         |
| Total                     |    GBP 2,184.00       |
   
Final approved invoice count: 4.

Invoices prevented from approval: 4.

 7. Known Limitations

- Gemini API availability and free-tier quota restrictions affected testing.
- Local extraction is sensitive to unfamiliar invoice layouts.
- OCR accuracy decreases with blurry or distorted images.
- Some extracted information requires manual correction.
- Duplicate detection is limited to the application's available approval history.
- The prototype does not connect to a real council payment system.
- Testing used a small synthetic invoice dataset and does not establish production-level accuracy.

 8. Conclusion

The application demonstrated invoice extraction, validation, duplicate detection, manual correction and controlled human approval.

Four invoices were approved following verification, while four unsafe or incomplete invoices were prevented from approval.

These results represent observed workflow outcomes, not 100% automatic extraction accuracy.

The main design principle is that extraction results should never be trusted blindly. When information is incomplete, inconsistent or uncertain, the application should prevent unsafe approval and require human intervention.
