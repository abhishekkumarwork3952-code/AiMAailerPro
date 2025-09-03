
# HTML to PDF/Image Conversion (Python + Playwright)

This project has been fixed to generate **real browser-rendered output** (with CSS & JS).

## Setup
```bash
pip install playwright
playwright install chromium
```

## Usage
Convert HTML to PDF:
```bash
python convert.py --input template.html --pdf output.pdf
```

Convert HTML to Image (PNG/JPEG):
```bash
python convert.py --input template.html --img output.png
```

Both together:
```bash
python convert.py --input template.html --pdf output.pdf --img output.png
```

---
⚡ This uses Playwright Chromium to capture pixel-perfect output exactly like a browser.
