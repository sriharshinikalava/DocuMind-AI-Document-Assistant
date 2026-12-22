
from app.services.document_service import extract_text_from_pdf


def test_extract_text_from_pdf(tmp_path):

    from pypdf import PdfWriter

    pdf_path = tmp_path / "sample.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=300, height=300)

    with open(pdf_path, "wb") as file:
        writer.write(file)

    result = extract_text_from_pdf(str(pdf_path))

    assert result == []
