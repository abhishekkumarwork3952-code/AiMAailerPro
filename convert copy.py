from playwright.sync_api import sync_playwright

def html_to_pdf(html_file, output_file):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file://{html_file}", wait_until="load")
        page.pdf(path=output_file, format="A4", print_background=True)
        browser.close()

def html_to_image(html_file, output_file):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file://{html_file}", wait_until="load")
        page.screenshot(path=output_file, full_page=True)
        browser.close()
