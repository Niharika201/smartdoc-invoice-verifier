
import streamlit as st
import pymupdf
import hashlib
import pandas as pd
import json
import math

from io import BytesIO
from PIL import Image

from hybrid_extractor import (
    extract_invoice_hybrid as extract_invoice
)

from validator import validate_invoice
from reviewer import review_invoice

from database import (
    init_db,
    check_duplicate,
    save_approved_invoice,
    get_invoice_history
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="SmartDoc Invoice Verifier",
    page_icon="📄",
    layout="wide"
)

init_db()

st.title("SmartDoc Invoice Verifier")
st.caption("ACCOUNTS PAYABLE  /  INVOICE REVIEW WORKSPACE")

st.write(
    "AI-powered invoice extraction, validation "
    "and duplicate detection."
)

st.caption(
    "Prototype: Use synthetic invoices only. "
    "Documents may be processed by an external AI service. "
    "Approval does not initiate a real payment."
)


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def reset_invoice_state():

    st.session_state["invoice_data"] = None
    st.session_state["reviewed_data"] = None
    st.session_state["approved"] = False
    st.session_state["extraction_error"] = None

    st.session_state["review_version"] = (
        st.session_state.get("review_version", 0) + 1
    )


def text_value(value):

    return "" if value is None else str(value)


def parse_number(value):

    if not str(value).strip():
        return None

    number = float(value)

    if not math.isfinite(number):
        raise ValueError("Amounts must be finite numbers.")

    return number


def display_amount(value, currency):

    if value is None:
        return "Not extracted"

    try:
        return f"{currency} {float(value):,.2f}"

    except (ValueError, TypeError):
        return "Invalid amount"


def display_validation(data):

    validation = validate_invoice(data)

    st.subheader("Validation Results")

    if validation["status"] == "VALIDATION_PASSED":

        st.success("All validation checks passed.")

    else:

        st.warning(
            f"{len(validation['issues'])} "
            "validation issue(s) detected."
        )

        for issue in validation["issues"]:
            st.warning(issue)

    return validation


def display_duplicate(data, file_hash):

    duplicate = check_duplicate(data, file_hash)

    st.subheader("Duplicate Check")

    if duplicate["is_duplicate"]:

        st.error(duplicate["reason"])

        existing = duplicate["existing_invoice"]

        st.write(
            "**Existing vendor:**",
            existing["vendor_name"]
        )

        st.write(
            "**Existing invoice number:**",
            existing["invoice_number"]
        )

        st.write(
            "**Existing total:**",
            existing["total"]
        )

    else:

        st.success(
            "No matching approved invoice found."
        )

    return duplicate


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("SmartDoc")

    st.caption("Accounts payable workspace")

    page = st.radio(
        "Navigation",
        ["Process Invoice", "Invoice History"]
    )

    st.divider()

    st.metric(
        "Approved Invoices",
        len(get_invoice_history())
    )

    st.divider()

    st.subheader("Extraction System")

    st.write("Primary: Gemini AI")
    st.write("Backup: PyMuPDF (digital PDFs)")
    st.write("Backup: Tesseract OCR (scans and images)")

    st.info(
        "AI assists with extraction. "
        "A human makes the final approval decision."
    )


# ==========================================
# INVOICE HISTORY
# ==========================================

if page == "Invoice History":

    st.header("Invoice History")
    st.caption("Approved records only. No real payments are initiated.")

    records = get_invoice_history()

    if records:

        st.success(
            f"{len(records)} approved invoice(s) found."
        )

        history_df = pd.DataFrame(records)
        st.dataframe(
            history_df,
            width="stretch",
            hide_index=True,
            column_config={
                "id": "Record ID",
                "vendor_name": "Supplier",
                "invoice_number": "Invoice number",
                "invoice_date": "Invoice date",
                "currency": "Currency",
                "total": st.column_config.NumberColumn("Total", format="%.2f"),
                "status": "Status",
                "approved_at": "Approved at (UTC)",
            },
        )

    else:

        st.info("No invoices have been approved yet.")


# ==========================================
# PROCESS INVOICE
# ==========================================

else:

    records = get_invoice_history()
    metric_count, metric_value, metric_safety = st.columns(3)
    metric_count.metric("Approved invoices", len(records))
    totals = {}
    for record in records:
        currency_code = str(record.get("currency") or "Unknown")
        try:
            amount = float(record.get("total"))
            if math.isfinite(amount):
                totals[currency_code] = totals.get(currency_code, 0.0) + amount
        except (ValueError, TypeError):
            pass
    if len(totals) == 1:
        code, amount = next(iter(totals.items()))
        metric_value.metric("Approved invoice value", display_amount(amount, code))
    elif totals:
        metric_value.metric("Approved invoice value", "Multiple currencies")
        metric_value.caption(" · ".join(display_amount(v, k) for k, v in sorted(totals.items())))
    else:
        metric_value.metric("Approved invoice value", "—")
    metric_safety.metric("Duplicate protection", "Enabled")
    st.divider()
    st.subheader("1. Upload a supplier invoice")
    st.caption("PDF, PNG, JPG or JPEG · Synthetic documents only")

    uploaded_file = st.file_uploader(
        "Upload an invoice",
        type=["pdf", "png", "jpg", "jpeg"]
    )

    if uploaded_file is None:

        reset_invoice_state()

        st.session_state["file_hash"] = None

        st.info("Upload an invoice to begin processing.")

        st.stop()

    file_bytes = uploaded_file.getvalue()

    file_hash = hashlib.sha256(
        file_bytes
    ).hexdigest()

    # Reset state when a different invoice is uploaded
    if st.session_state.get("file_hash") != file_hash:

        reset_invoice_state()

        st.session_state["file_hash"] = file_hash

    st.success("Invoice uploaded successfully!")

    st.write("**File name:**", uploaded_file.name)

    st.write(
        "**File size:**",
        f"{uploaded_file.size / 1024:.2f} KB"
    )

    # Detect identical documents before calling Gemini
    existing_file = check_duplicate({}, file_hash)

    already_approved = st.session_state.get(
        "approved", False
    )

    if existing_file["is_duplicate"] and not already_approved:

        st.error(
            "Duplicate document detected. "
            "This file has already been approved."
        )

        st.write(
            "**Existing invoice:**",
            existing_file["existing_invoice"][
                "invoice_number"
            ]
        )

    preview_col, analysis_col = st.columns(2)

    preview_success = False


    # ======================================
    # ORIGINAL DOCUMENT PREVIEW
    # ======================================

    with preview_col:

        st.subheader("2. Original Invoice")

        try:

            if uploaded_file.type == "application/pdf":

                with pymupdf.open(
                    stream=file_bytes,
                    filetype="pdf"
                ) as document:

                    st.caption(
                        f"Total pages: {len(document)}"
                    )

                    for page_number, pdf_page in enumerate(
                        document, start=1
                    ):

                        st.caption(f"Page {page_number}")

                        pixmap = pdf_page.get_pixmap(
                            matrix=pymupdf.Matrix(1.5, 1.5)
                        )

                        st.image(
                            pixmap.tobytes("png"),
                            width="stretch"
                        )

            else:

                image = Image.open(BytesIO(file_bytes))

                st.image(image, width="stretch")

            preview_success = True

        except Exception:

            st.error(
                "Unable to preview this document."
            )


    # ======================================
    # INVOICE ANALYSIS
    # ======================================

    with analysis_col:

        st.subheader("3. Invoice Analysis")

        if not preview_success:

            st.stop()

        if st.button(
            "Extract & Verify Invoice",
            type="primary",
            width="stretch",
            disabled=existing_file["is_duplicate"]
        ):

            reset_invoice_state()

            try:

                with st.spinner(
                    "Reading invoice using Gemini AI "
                    "or local fallback..."
                ):

                    data = extract_invoice(
                        file_bytes,
                        uploaded_file.type
                    )

                if not isinstance(data, dict):

                    raise ValueError(
                        "Invalid extraction response."
                    )

                st.session_state["invoice_data"] = data

            except Exception as error:

                code = getattr(error, "code", None)

                st.session_state["extraction_error"] = (
                    f"Extraction failed. "
                    f"Error: {type(error).__name__}. "
                    f"Status: {code}. "
                    "Please retry or check the document."
                )

        error = st.session_state.get("extraction_error")

        if error:

            st.error(error)

            st.warning(
                "Approval is unavailable because "
                "invoice extraction failed."
            )

        original_data = st.session_state.get("invoice_data")

        if original_data is None:

            if not error and not existing_file["is_duplicate"]:

                st.info(
                    "Click Extract & Verify Invoice "
                    "to begin analysis."
                )

            st.stop()

        reviewed_data = st.session_state.get("reviewed_data")

        active_data = (
            reviewed_data
            if reviewed_data is not None
            else original_data
        )

        extraction_validation = validate_invoice(original_data)
        if extraction_validation["status"] == "VALIDATION_PASSED":
            st.success("Extraction completed — verify against the original before approval.")
        else:
            st.warning("Extraction completed with issues — human review required.")
            st.caption("Some information may be missing, uncertain or inconsistent. See Validation Results below.")

        method = original_data.get(
            "extraction_method", "Unknown"
        )

        st.write("**Extraction method:**", method)

        if method in ("Local PDF fallback", "Local OCR fallback"):

            st.warning(
                f"{method} was used. "
                "Carefully verify all extracted fields against the original."
            )

            st.caption(
                original_data.get("fallback_reason", "")
            )


        # ==================================
        # EXTRACTED INFORMATION
        # ==================================

        st.subheader("Invoice Information")

        st.write(
            "**Vendor:**",
            active_data.get("vendor_name") or "Not extracted"
        )

        st.write(
            "**Invoice number:**",
            active_data.get("invoice_number") or "Not extracted"
        )

        st.write(
            "**Invoice date:**",
            active_data.get("invoice_date") or "Not extracted"
        )

        st.write(
            "**Due date:**",
            active_data.get("due_date") or "Not extracted"
        )

        st.write(
            "**Currency:**",
            active_data.get("currency") or "Not extracted"
        )

        st.subheader("Line Items")

        items = active_data.get("line_items")

        if isinstance(items, list) and items:

            st.dataframe(
                items,
                width="stretch",
                hide_index=True,
                column_config={
                    "description": "Description",
                    "quantity": "Qty",
                    "unit_price": st.column_config.NumberColumn("Unit price", format="%.2f"),
                    "amount": st.column_config.NumberColumn("Amount", format="%.2f"),
                },
            )

        else:

            st.warning("No line items extracted.")


        # ==================================
        # INVOICE TOTALS
        # ==================================

        st.subheader("Invoice Totals")

        currency = active_data.get("currency") or ""

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Subtotal",
            display_amount(
                active_data.get("subtotal"), currency
            )
        )

        c2.metric(
            "Tax",
            display_amount(
                active_data.get("tax"), currency
            )
        )

        c3.metric(
            "Total",
            display_amount(
                active_data.get("total"), currency
            )
        )

        st.divider()

        validation = display_validation(active_data)

        already_approved = st.session_state.get(
            "approved", False
        )

        if already_approved:

            st.success("APPROVED")

            st.info(
                "Invoice saved successfully "
                "to the approval history."
            )

        else:

            duplicate = display_duplicate(
                active_data, file_hash
            )

            st.divider()


            # ==============================
            # MANUAL REVIEW FORM
            # ==============================

            if reviewed_data is None:

                st.subheader("4. Manual Review & Correction")

                st.warning(
                    "Compare every field with the original "
                    "invoice. Correct extraction mistakes only. "
                    "Do not alter genuine supplier errors."
                )

                version = st.session_state.get(
                    "review_version", 0
                )

                with st.form(f"review_form_{version}"):

                    vendor = st.text_input(
                        "Vendor name",
                        value=text_value(
                            original_data.get("vendor_name")
                        )
                    )

                    invoice_number = st.text_input(
                        "Invoice number",
                        value=text_value(
                            original_data.get("invoice_number")
                        )
                    )

                    invoice_date = st.text_input(
                        "Invoice date (YYYY-MM-DD)",
                        value=text_value(
                            original_data.get("invoice_date")
                        )
                    )

                    due_date = st.text_input(
                        "Due date (YYYY-MM-DD)",
                        value=text_value(
                            original_data.get("due_date")
                        )
                    )

                    edited_currency = st.text_input(
                        "Currency",
                        value=text_value(
                            original_data.get("currency")
                        )
                    )

                    st.write("**Edit Line Items**")

                    columns = [
                        "description",
                        "quantity",
                        "unit_price",
                        "amount"
                    ]

                    raw_items = original_data.get(
                        "line_items", []
                    )

                    if not isinstance(raw_items, list):
                        raw_items = []

                    raw_items = [
                        item for item in raw_items
                        if isinstance(item, dict)
                    ]

                    item_df = pd.DataFrame(
                        raw_items,
                        columns=columns
                    )

                    item_df["description"] = (
                        item_df["description"].astype("string")
                    )

                    for column in [
                        "quantity", "unit_price", "amount"
                    ]:

                        item_df[column] = pd.to_numeric(
                            item_df[column],
                            errors="coerce"
                        )

                    edited_items = st.data_editor(
                        item_df,
                        num_rows="dynamic",
                        width="stretch",
                        hide_index=True,
                        key=f"line_editor_{version}"
                    )

                    subtotal = st.text_input(
                        "Subtotal",
                        value=text_value(
                            original_data.get("subtotal")
                        )
                    )

                    tax = st.text_input(
                        "Tax / VAT",
                        value=text_value(
                            original_data.get("tax")
                        )
                    )

                    total = st.text_input(
                        "Total payable",
                        value=text_value(
                            original_data.get("total")
                        )
                    )

                    st.write("**Original extraction warnings**")

                    warnings = original_data.get(
                        "extraction_warnings", []
                    )

                    if warnings:

                        for warning in warnings:
                            st.warning(warning)

                    else:

                        st.caption("No extraction warnings.")

                    review_note = st.text_area(
                        "Review note (required)",
                        placeholder=(
                            "Explain what you checked "
                            "and any corrections made."
                        )
                    )

                    confirmed = st.checkbox(
                        "I have compared all fields and line "
                        "items with the original document, "
                        "resolved extraction uncertainties "
                        "and confirmed the information is accurate."
                    )

                    submitted = st.form_submit_button(
                        "Revalidate Invoice",
                        type="primary",
                        width="stretch"
                    )

                if submitted:

                    try:

                        corrected_data = {
                            "vendor_name": vendor.strip() or None,
                            "invoice_number": (
                                invoice_number.strip() or None
                            ),
                            "invoice_date": (
                                invoice_date.strip() or None
                            ),
                            "due_date": due_date.strip() or None,
                            "currency": (
                                edited_currency.strip().upper()
                                or None
                            ),
                            "line_items": json.loads(
                                edited_items.to_json(
                                    orient="records"
                                )
                            ),
                            "subtotal": parse_number(subtotal),
                            "tax": parse_number(tax),
                            "total": parse_number(total)
                        }

                        result = review_invoice(
                            original_data,
                            corrected_data,
                            confirmed=confirmed,
                            review_note=review_note
                        )

                        st.session_state["reviewed_data"] = (
                            result["invoice_data"]
                        )

                        st.rerun()

                    except (ValueError, TypeError) as error:

                        st.error(str(error))

                st.subheader("Final Invoice Status")

                if duplicate["is_duplicate"]:

                    st.error(
                        "POSSIBLE DUPLICATE — APPROVAL BLOCKED"
                    )

                else:

                    st.warning("NEEDS HUMAN REVIEW")

                    st.caption(
                        "Complete manual verification "
                        "before approval."
                    )


            # ==============================
            # REVIEWED INVOICE AND APPROVAL
            # ==============================

            else:

                st.subheader("Manual Review Results")

                st.info("Review submitted. Check the validation and final status before approval.")

                review_details = reviewed_data.get(
                    "review_details", {}
                )

                st.write(
                    "**Review note:**",
                    review_details.get("review_note", "")
                )

                changes = review_details.get("changes", [])

                st.write(
                    "**Fields corrected:**",
                    len(changes)
                )

                if changes:

                    with st.expander("View Corrections"):

                        st.json(changes)

                if st.button(
                    "Edit Review Again",
                    width="stretch"
                ):

                    st.session_state["reviewed_data"] = None

                    st.session_state["review_version"] = (
                        st.session_state.get(
                            "review_version", 0
                        ) + 1
                    )

                    st.rerun()

                st.divider()

                st.subheader("Final Invoice Status")

                if duplicate["is_duplicate"]:

                    st.error(
                        "POSSIBLE DUPLICATE — APPROVAL BLOCKED"
                    )

                elif (
                    validation["status"]
                    != "VALIDATION_PASSED"
                ):

                    st.error(
                        "VALIDATION FAILED — APPROVAL BLOCKED"
                    )

                    st.caption(
                        "Resolve extraction errors or refer "
                        "incorrect invoices to the supplier."
                    )

                else:

                    st.success("READY FOR HUMAN APPROVAL")

                    if st.button(
                        "Approve Invoice",
                        type="primary",
                        width="stretch"
                    ):

                        result = save_approved_invoice(
                            reviewed_data,
                            file_hash
                        )

                        if result["success"]:

                            st.session_state["approved"] = True

                            st.rerun()

                        else:

                            st.error(result["message"])


        # ==================================
        # AUDIT INFORMATION
        # ==================================

        st.divider()

        with st.expander("View Original Extracted JSON"):

            st.json(original_data)

        if reviewed_data is not None:

            with st.expander("View Reviewed JSON & Audit Trail"):

                st.json(reviewed_data)
