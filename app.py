from flask import Flask, render_template

app = Flask(__name__)

TOOLS = [
    {"name": "Image Converter", "slug": "image-converter", "desc": "Convert images between JPG, PNG, WEBP, and HEIC.", "status": "coming soon"},
    {"name": "PDF Tools", "slug": "pdf-tools", "desc": "Merge, split, and compress PDF files.", "status": "coming soon"},
    {"name": "Document Converter", "slug": "document-converter", "desc": "Convert Word, Excel, PowerPoint, and PDF files.", "status": "coming soon"},
    {"name": "Video Downloader", "slug": "video-downloader", "desc": "Download public videos from supported platforms.", "status": "coming soon"},
    {"name": "QR Code Generator", "slug": "qr-generator", "desc": "Create QR codes from any text or link.", "status": "coming soon"},
]


@app.route("/")
def index():
    return render_template("index.html", tools=TOOLS)


if __name__ == "__main__":
    app.run(debug=True)
