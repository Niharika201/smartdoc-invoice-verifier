 Questions & Assumptions — SmartDoc Invoice Verifier

 1. Understanding the Problem

The city council receives hundreds of supplier invoices every week in different formats and layouts. Accounts payable staff manually enter invoice information into the payment system, which creates opportunities for human error and duplicate payments.

The objective of this prototype is to reduce manual data entry while helping staff identify incomplete, incorrect or potentially duplicate invoices before approval.

The application assists human decision-making rather than replacing it.

 2. Questions Asked Before Development

Before starting development, I asked the hiring team the following questions.

 Q1. Existing Invoice and Payment History

Does the council have an existing invoice or payment history that can be used for duplicate detection, or should the prototype simulate this using a local database?

Assumption: A local SQLite database is sufficient for demonstrating duplicate detection and approval history.

 Q2. Mandatory Fields and Validation Rules

Are there any specific invoice fields or validation rules that must be satisfied before an invoice can be approved?

Assumption: The prototype requires essential supplier details, invoice identifiers, dates, currency, line items and monetary totals. Arithmetic inconsistencies and missing mandatory information must prevent approval.

 Q3. Data Privacy

Are there any data privacy restrictions on sending invoice documents to external AI services for extraction?

Assumption: Only synthetic invoices are used during development and demonstration. Real council invoices should not be sent to an external AI provider without appropriate authorization and security assessment.

Q4. Human Review and Correction

Should clerks be able to correct extracted information and manually approve invoices after reviewing flagged issues?

Assumption:Clerks can correct extraction mistakes after comparing them with the original invoice. They must not fabricate missing supplier information or change genuine supplier errors simply to bypass validation.

Final approval requires human involvement.


3. Assumptions Made During Development

- Document Formats

The prototype supports PDF, PNG, JPG and JPEG documents.

Invoices may contain embedded digital text or scanned images and may span multiple pages.

- Language

The prototype primarily targets English-language invoices.

Multilingual invoice processing is outside the current scope.

-AI Extraction

Google Gemini is used as the primary AI extraction service.

AI-generated information is treated as unverified data rather than guaranteed factual information.

Missing or uncertain values must be flagged instead of invented.

- Fallback Extraction

External AI services may become temporarily unavailable or exceed usage quotas.

PyMuPDF provides local extraction for digital PDFs, while Tesseract OCR provides local extraction for scanned documents and images.

Fallback extraction requires careful human verification.

- Financial Validation

The prototype checks monetary consistency using the extracted invoice values.

Line-item quantities, unit prices, amounts, subtotal, tax and grand total are checked where applicable.

A fixed VAT rate is not assumed to apply to every supplier invoice.

Complex discounts, shipping charges and specialized tax arrangements may require additional validation rules.

- Duplicate Detection

The prototype uses document fingerprints and normalized supplier names combined with invoice numbers to identify previously approved invoices.

Duplicate detection is limited to records available in the local database.

The prototype cannot guarantee detection of duplicates in external payment systems or invoices submitted using substantially different supplier identifiers.

- Human Approval

The application does not automatically initiate payments.

A clerk must review invoice information and resolve extraction uncertainties before approval.

Invoices with unresolved validation issues or detected duplicates must remain blocked.

- Auditability

Original extraction results and reviewed information should remain distinguishable.

Manual corrections and review notes provide evidence of how extraction errors were handled.

- Storage

SQLite is used for simplicity and ease of local development.

A production deployment would require stronger access controls, backup procedures, concurrency management and an appropriate database architecture.

 4. Design Decisions and Trade-offs

| Decision                | Reason                                                                      |
| Python                  | Suitable for document processing, AI integration and rapid prototyping.     |
| Streamlit               | Enables a functional web interface without unnecessary frontend complexity. |
| Gemini AI               | Supports flexible extraction from different invoice layouts.                |
| PyMuPDF                 | Provides local extraction when the AI service is unavailable.               |
| Tesseract OCR           | Supports scanned documents without relying entirely on external services.   |
| SQLite                  | Provides persistent local approval history with minimal setup.              |
| Rule-based validation   | Makes financial checks predictable and explainable.                         |
| Human review            | Reduces the risk of approving incorrect AI-generated information.           |

I prioritized reliable validation, duplicate prevention and transparent human review over attempting to achieve perfect automatic extraction.

 5. Out of Scope

The following features are outside the scope of this prototype:

- Real payment execution.
- Integration with existing council accounting systems.
- Supplier bank account verification.
- Purchase order matching.
- Production authentication and role-based permissions.
- Enterprise-level document storage and security.
- Large-scale concurrent invoice processing.
- Guaranteed extraction accuracy across all invoice formats.

These features would require further discussion with the council.

 6. Known Risks and Mitigation

| Risk                                   | Mitigation                                                 |
| AI service unavailable                 | Local PDF and OCR fallback extraction.                     |
| AI produces incorrect information      | Rule-based validation and human verification.              |
| Poor-quality scanned document          | Flag incomplete extraction and prevent unsafe approval.    |
| Duplicate invoice submission           | Document fingerprint and supplier/invoice-number matching. |
| Incorrect supplier totals              | Arithmetic validation and approval blocking.               |
| Sensitive financial information        | Restrict prototype testing to synthetic documents.         |
| Incorrect manual corrections           | Preserve original extraction and record review information.|

 7. Future Improvements

With more time and confirmed customer requirements, I would improve the system by:

- Integrating with the council's existing financial systems.
- Improving OCR preprocessing and extraction accuracy.
- Introducing supplier master-data verification.
- Supporting purchase order matching.
- Adding authentication and role-based approval permissions.
- Improving duplicate detection using additional supplier identifiers.
- Adding production-grade audit logging and secure document storage.
- Expanding automated testing using a larger and more diverse invoice dataset.

 8. Conclusion

The prototype was developed using documented assumptions where customer requirements were not fully specified.

The primary objective was not simply to extract invoice data, but to help clerks determine whether an invoice is suitable for approval or requires further investigation.

The design prioritizes transparency, financial accuracy, duplicate prevention and human accountability.
