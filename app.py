from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from tools.image_converter import convert_image, ImageConversionError, OUTPUT_FORMATS, HEIC_SUPPORTED
from tools.pdf_tools import merge_pdfs, extract_pages, compress_pdf, PdfToolError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB upload limit
app.secret_key = "change-this-before-deploying"

TOOLS = [
    {"name": "Image Converter", "slug": "image-converter", "desc": "Convert images between JPG, PNG, WEBP, BMP, and GIF. HEIC photos supported.", "status": "available"},
    {"name": "PDF Tools", "slug": "pdf-tools", "desc": "Merge PDFs, extract pages, and compress PDF files.", "status": "available"},
    {"name": "Document Converter", "slug": "document-converter", "desc": "Convert Word, Excel, PowerPoint, and PDF files.", "status": "coming soon"},
    {"name": "Video Downloader", "slug": "video-downloader", "desc": "Download public videos from supported platforms.", "status": "coming soon"},
    {"name": "QR Code Generator", "slug": "qr-generator", "desc": "Create QR codes from any text or link.", "status": "coming soon"},
]


@app.route("/")
def index():
    return render_template("index.html", tools=TOOLS)


@app.route("/image-converter", methods=["GET"])
def image_converter_page():
    return render_template("image_converter.html", formats=OUTPUT_FORMATS, heic=HEIC_SUPPORTED)


@app.route("/image-converter", methods=["POST"])
def image_converter_convert():
    uploaded = request.files.get("image")
    target = request.form.get("format", "")
    quality = request.form.get("quality", "85")

    if not uploaded or uploaded.filename == "":
        flash("Please choose an image to convert.")
        return redirect(url_for("image_converter_page"))

    if target not in OUTPUT_FORMATS:
        flash("Please choose a valid output format.")
        return redirect(url_for("image_converter_page"))

    try:
        quality = max(1, min(100, int(quality)))
    except ValueError:
        quality = 85

    try:
        output, mimetype, extension = convert_image(uploaded, target, quality)
    except ImageConversionError as err:
        flash(str(err))
        return redirect(url_for("image_converter_page"))

    base_name = uploaded.filename.rsplit(".", 1)[0] or "converted"
    return send_file(output, mimetype=mimetype, as_attachment=True, download_name=f"{base_name}.{extension}")


@app.route("/pdf-tools")
def pdf_tools_page():
    return render_template("pdf_tools.html")


@app.route("/pdf-tools/merge", methods=["POST"])
def pdf_merge():
    files = [f for f in request.files.getlist("pdfs") if f.filename]
    try:
        output = merge_pdfs(files)
    except PdfToolError as err:
        flash(str(err))
        return redirect(url_for("pdf_tools_page"))
    return send_file(output, mimetype="application/pdf", as_attachment=True, download_name="merged.pdf")


@app.route("/pdf-tools/split", methods=["POST"])
def pdf_split():
    uploaded = request.files.get("pdf")
    pages = request.form.get("pages", "").strip()
    if not uploaded or uploaded.filename == "":
        flash("Please choose a PDF file.")
        return redirect(url_for("pdf_tools_page"))
    try:
        output = extract_pages(uploaded, pages)
    except PdfToolError as err:
        flash(str(err))
        return redirect(url_for("pdf_tools_page"))
    base_name = uploaded.filename.rsplit(".", 1)[0] or "document"
    return send_file(output, mimetype="application/pdf", as_attachment=True, download_name=f"{base_name}-extracted.pdf")


@app.route("/pdf-tools/compress", methods=["POST"])
def pdf_compress():
    uploaded = request.files.get("pdf")
    if not uploaded or uploaded.filename == "":
        flash("Please choose a PDF file.")
        return redirect(url_for("pdf_tools_page"))
    try:
        output = compress_pdf(uploaded)
    except PdfToolError as err:
        flash(str(err))
        return redirect(url_for("pdf_tools_page"))
    base_name = uploaded.filename.rsplit(".", 1)[0] or "document"
    return send_file(output, mimetype="application/pdf", as_attachment=True, download_name=f"{base_name}-compressed.pdf")


@app.errorhandler(413)
def file_too_large(_err):
    flash("That upload is larger than 20 MB. Please choose smaller files.")
    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
