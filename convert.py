
import argparse
import os
from playwright.sync_api import sync_playwright

def html_to_pdf(html_file, output_pdf):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file:///{os.path.abspath(html_file)}")
        page.pdf(path=output_pdf, format="A4")
        browser.close()

def html_to_image(html_file, output_img):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file:///{os.path.abspath(html_file)}")
        page.screenshot(path=output_img, full_page=True)
        browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert HTML to PDF or Image using Playwright")
    parser.add_argument("--input", required=True, help="Path to HTML file")
    parser.add_argument("--pdf", help="Output PDF path")
    parser.add_argument("--img", help="Output Image path (PNG/JPG)")
    args = parser.parse_args()

    if args.pdf:
        html_to_pdf(args.input, args.pdf)
        print(f"PDF saved at {args.pdf}")

    if args.img:
        html_to_image(args.input, args.img)
        print(f"Image saved at {args.img}")
