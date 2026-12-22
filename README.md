## The Invoice That Almost Got Paid: Maram Niharika Yadav

Associate Developer — Early Careers Hiring Challenge

An AI-assisted invoice processing application that extracts supplier invoice information, validates financial calculations, detects duplicates and supports controlled human approval.

## The problem, in my words

The city council receives hundreds of supplier invoices every week as PDFs and scanned documents. Accounts payable staff manually enter invoice information into their payment system, which is time-consuming and creates opportunities for errors.

A duplicate invoice was previously paid, highlighting the need for better invoice verification.

I understood that the challenge was not simply to extract text from invoices. The application must help clerks distinguish between invoices that are suitable for approval and invoices that require further investigation.

My solution combines AI extraction, deterministic validation, duplicate detection and human review to reduce the risk of incorrect or duplicate approvals.

## Questions I asked (and the answers), and questions I'd still ask

Before development, I asked the hiring team about:

- Existing invoice and payment history for duplicate detection.
- Mandatory invoice fields and financial validation requirements.
- Data privacy restrictions when using external AI services.
- Manual correction and human approval requirements.

I proceeded using documented assumptions where answers were unavailable.

Additional questions include supplier identification, purchase order matching, approval permissions, accounting system integration and document retention policies.

## Assumptions I made

- Only synthetic invoices are used for development and demonstration.
- The prototype primarily supports English-language invoices.
- PDF, PNG, JPG and JPEG documents are supported.
- SQLite simulates the council's existing invoice approval history.
- AI-generated information must be verified before approval.
- Missing or unreadable information must not be fabricated.
- Clerks may correct extraction mistakes but must not alter genuine supplier errors.
- Duplicate invoices and unresolved validation errors must prevent approval.
- Approval records a decision within the prototype and does not initiate an actual payment.

## What I built and how to run it

### Core features

- Invoice upload and original document preview.
- AI-powered structured invoice extraction.
- Local digital PDF extraction.
- Tesseract OCR for scanned invoices and images.
- Multipage invoice support.
- Financial arithmetic validation.
- Mandatory field validation.
- Invoice date validation.
- Duplicate detection using document fingerprints and supplier/invoice-number matching.
- Manual review and correction.
- Review notes and correction audit information.
- Controlled human approval.
- Persistent invoice history.
- Dashboard showing approved invoice counts and values.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Application and business logic |
| Streamlit | Web application interface |
| Google Gemini | Primary AI invoice extraction |
| PyMuPDF | PDF preview and local text extraction |
| Tesseract OCR | Scanned document text extraction |
| pytesseract | Python integration with Tesseract |
| Pillow | Image processing |
| SQLite | Invoice approval history |
| python-dotenv | Environment variable management |
| Git and GitHub | Version control |

### Application workflow

1. The clerk uploads a supplier invoice.
2. The application checks whether the document has already been approved.
3. Gemini attempts to extract structured invoice information.
4. If Gemini is unavailable, the application attempts local PDF or OCR extraction.
5. Extracted fields and monetary calculations are validated.
6. The application checks for matching approved invoices.
7. The clerk compares extracted information with the original document.
8. Extraction mistakes can be corrected and revalidated.
9. Valid invoices can be approved by a human.
10. Approved invoices are recorded in SQLite.

Invoices with unresolved errors or duplicate matches remain blocked.

## Project structure

```text
smartdoc-invoice-verifier/
├── app.py
├── extractor.py
├── local_extractor.py
├── hybrid_extractor.py
├── validator.py
├── database.py
├── reviewer.py
├── test_validator.py
├── test_database.py
├── test_reviewer.py
├── test_local.py
├── test_ocr.py
├── invoice_dataset/
├── docs/
│   ├── VERIFICATION_LOG.md
│   └── QUESTIONS_AND_ASSUMPTIONS.md
├── requirements.txt
├── packages.txt
├── .env.example
├── .gitattributes
├── .gitignore
└── README.md
```

## Installation and setup

1. Clone the repository:

   ```powershell
   git clone https://github.com/Niharika201/smartdoc-invoice-verifier.git
   cd smartdoc-invoice-verifier
   ```

2. Create and activate a virtual environment (Windows PowerShell):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install Python dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Configure Gemini AI: copy `.env.example` to `.env` and configure `GEMINI_API_KEY` and `GEMINI_MODEL` using your own credentials. Never commit `.env`.

5. Install Tesseract OCR. The default Windows executable path is `C:\Program Files\Tesseract-OCR\tesseract.exe`.

6. Initialize the database:

   ```powershell
   python database.py
   ```

7. Run the application:

   ```powershell
   python -m streamlit run app.py
   ```

Open the local application at [http://localhost:8501](http://localhost:8501).

### Design choices

I selected Streamlit to prioritize a working application and reliable invoice processing rather than spending excessive time building a complex frontend.

Gemini provides flexible document extraction, while PyMuPDF and Tesseract reduce dependency on external AI availability.

Financial validation is implemented using predictable rules rather than relying entirely on AI-generated judgments.

SQLite provides a lightweight way to demonstrate persistent approval history and duplicate prevention.

The final approval decision remains with a human clerk.

## How I checked it works

Eight synthetic invoices were tested, covering standard documents, alternative layouts, scans, duplicate submissions, incorrect totals, missing fields, blurry images and multipage invoices.

| Test invoice          | Outcome                |
| --- | --- |
| Clean invoice         | Approved               |
| Different layout      | Corrected and approved |
| Scanned invoice       | Approved               |
| Duplicate invoice     | Blocked                |
| Incorrect total       | Blocked                |
| Missing fields        | Blocked                |
| Blurry invoice        | Blocked                |
| Multipage invoice     | Corrected and approved |

Four invoices were approved following human verification, while four were prevented from approval.

The total approved invoice value in the demonstration database was GBP 2,184.00.

These results describe approval outcomes rather than perfect automatic extraction accuracy.

### Automated tests

| Test suite                       |   Result       |
| --- | --- |
| Invoice validation               |   6/6 passed   |
| Database and duplicate detection |   9/9 passed   |
| Manual review and correction     |   6/6 passed   |
| Total                            |   21/21 passed |

Running the automated tests:

```powershell
python test_validator.py
python test_database.py
python test_reviewer.py
```

Additional extraction testing:

```powershell
python test_local.py
python test_ocr.py
```

The detailed verification log includes extraction failures, manual corrections and the methods used to check invoice information.

### Known limitations

- Gemini API availability and free-tier quota restrictions affected testing.
- Gemini currently returns a 403 error in the cloud environment; the application uses local PDF extraction or OCR as a fallback.
- SQLite storage on Streamlit Community Cloud may reset after restarts or redeployment.
- Local extraction is sensitive to unfamiliar document layouts.
- Poor-quality images can result in incomplete OCR extraction.
- Some invoices require manual corrections.
- Duplicate detection is limited to available approval history.
- Complex discounts and tax arrangements may require additional validation rules.
- The application has not been tested at production scale.
- The prototype does not connect to a real payment system.
- Production authentication and role-based access controls are outside the current scope.

## How I used AI tools

I used ChatGPT as a development assistant throughout the challenge.

AI assistance was used for:

- Understanding the problem statement.
- Planning the application architecture.
- Generating and refining Python code.
- Debugging API and extraction errors.
- Designing validation and duplicate detection logic.
- Integrating local PDF extraction and Tesseract OCR.
- Preparing automated test cases.
- Improving the Streamlit interface.
- Preparing project documentation.

I followed a step-by-step development process, ran the application locally, executed test scripts, inspected extracted information and tested approval behaviour using synthetic invoices.

When Gemini became unavailable because of service and quota restrictions, I introduced local extraction alternatives rather than making the application entirely dependent on the external service.

AI-generated code and suggestions were evaluated through local execution and testing. I remain responsible for understanding and explaining the submitted implementation.

**AI conversation transcript:** [View conversation](https://chatgpt.com/share/6b2a7dc2-4c20-83ec-8ee5-f235ca1716f2)

## What I'd do next with more time

- Add field-level confidence indicators and source references.
- Expand automated extraction and integration testing.
- Integrate with existing council accounting systems.
- Introduce supplier and purchase order verification.
- Improve duplicate detection using supplier master data.
- Add authentication and role-based approval permissions.
- Implement production-grade audit logging and secure storage.
- Improve scalability and database concurrency handling.

My priority would be to improve reliability and security before enabling the system to process real financial documents.

## Demo

1. [GitHub repository](https://github.com/Niharika201/smartdoc-invoice-verifier)
2. [Live application](https://smartdoc-invoice-verifier-izddpzpvjehqotvj2adpef.streamlit.app/)
3. [Demo video](https://drive.google.com/file/d/1aFE5AIK7t7B7Wag9JEklDMNii9-a2pOp/view?usp=sharing)
