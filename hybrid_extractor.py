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
        error_type = type(error).__name__

        # Fall back for API, configuration,
        # connection and response parsing failures.
        fallback_codes = [
            400, 401, 403, 404, 408,
            429, 500, 502, 503, 504
        ]

        if (
            status_code not in fallback_codes
            and not isinstance(
                error,
                (ValueError, ConnectionError, TimeoutError)
            )
        ):
            raise

        if status_code is not None:
            reason = f"Gemini API error {status_code}"
        else:
            reason = f"Gemini extraction error: {error_type}"

        print(
            f"{reason}. Attempting local extraction.",
            flush=True
        )

        try:

            data = extract_invoice_locally(
                file_bytes,
                mime_type
            )

            data["fallback_reason"] = reason

            return data

        except Exception as local_error:

            print(
                f"Local extraction failed: "
                f"{type(local_error).__name__}",
                flush=True
            )

            raise RuntimeError(
                "Both Gemini and local extraction failed."
            ) from local_error
