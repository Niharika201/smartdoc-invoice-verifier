
from extractor import extract_invoice
from local_extractor import extract_invoice_locally


def extract_invoice_hybrid(file_bytes, mime_type):

    try:

        # Primary method: Gemini AI
        data = extract_invoice(
            file_bytes,
            mime_type
        )

        data["extraction_method"] = "Gemini AI"

        return data

    except Exception as error:

        status_code = getattr(error, "code", None)

        # Fall back only for API availability
        # and quota-related failures.
        fallback_codes = [
            429, 500, 502, 503, 504
        ]

        if status_code not in fallback_codes:
            raise

        print(
            f"Gemini extraction failed: {status_code}. "
            "Attempting local extraction."
        )

        try:

            data = extract_invoice_locally(
                file_bytes,
                mime_type
            )

            data["fallback_reason"] = (
                f"Gemini API error {status_code}"
            )

            return data

        except Exception as local_error:

            raise RuntimeError(
                "Both Gemini and local "
                "extraction failed."
            ) from local_error
