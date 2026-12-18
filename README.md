# Daily Tools Website

A website with everyday tools in one place: document and PDF conversion, image conversion, QR codes, and a downloader for public videos.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000

## Project structure

```
app.py              Flask app and tool registry
tools/              One module per tool (added in later phases)
templates/          HTML templates
static/             CSS and JavaScript
```

## Status

- [x] Phase 1: project setup and homepage
- [x] Phase 2: image converter
- [x] Phase 3: PDF tools (merge, extract, compress)
- [ ] Phase 4: video downloader (public content only)
- [ ] Phase 5: limits, cleanup, and deployment
