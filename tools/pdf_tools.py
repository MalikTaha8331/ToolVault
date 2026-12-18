import io
from pypdf import PdfReader, PdfWriter

MAX_MERGE_FILES = 20


class PdfToolError(Exception):
    pass


def _read(file_storage):
    try:
        reader = PdfReader(io.BytesIO(file_storage.read()))
    except Exception:
        raise PdfToolError(f"'{file_storage.filename}' is not a valid PDF file.")
    if reader.is_encrypted:
        raise PdfToolError(f"'{file_storage.filename}' is password-protected, which is not supported yet.")
    return reader


def _to_output(writer):
    output = io.BytesIO()
    writer.write(output)
    output.seek(0)
    return output


def parse_page_ranges(text, total_pages):
    """Turn '1-3,5' into zero-based page indexes [0, 1, 2, 4]."""
    pages = set()
    for part in text.replace(" ", "").split(","):
        if not part:
            continue
        try:
            if "-" in part:
                start_text, end_text = part.split("-", 1)
                start, end = int(start_text), int(end_text)
            else:
                start = end = int(part)
        except ValueError:
            raise PdfToolError(f"'{part}' is not a valid page number or range.")
        if start < 1 or end > total_pages or start > end:
            raise PdfToolError(f"Pages must be between 1 and {total_pages}. Check '{part}'.")
        pages.update(range(start - 1, end))
    if not pages:
        raise PdfToolError("Please enter at least one page number.")
    return sorted(pages)


def merge_pdfs(files):
    if len(files) < 2:
        raise PdfToolError("Please choose at least two PDF files to merge.")
    if len(files) > MAX_MERGE_FILES:
        raise PdfToolError(f"You can merge up to {MAX_MERGE_FILES} files at a time.")

    writer = PdfWriter()
    for file_storage in files:
        reader = _read(file_storage)
        for page in reader.pages:
            writer.add_page(page)
    return _to_output(writer)


def extract_pages(file_storage, page_text):
    reader = _read(file_storage)
    indexes = parse_page_ranges(page_text, len(reader.pages))
    writer = PdfWriter()
    for index in indexes:
        writer.add_page(reader.pages[index])
    return _to_output(writer)


def compress_pdf(file_storage):
    reader = _read(file_storage)
    writer = PdfWriter(clone_from=reader)
    for page in writer.pages:
        page.compress_content_streams()
    writer.compress_identical_objects(remove_identicals=True, remove_orphans=True)
    return _to_output(writer)
