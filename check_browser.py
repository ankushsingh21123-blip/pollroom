"""Test keyboard submission against a temporary Flask database at three widths."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright
from app import create_app


def check(browser, width, database):
    page = browser.new_page(viewport={"width": width, "height": 820})
    page.set_default_timeout(9000)
    client = create_app(str(database)).test_client()
    held, errors = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))

    def serve(route):
        request = route.request
        url = urlsplit(request.url)
        if url.hostname != 'demo.test':
            return route.abort()
        response = client.open(url.path, method=request.method, data=request.post_data,
                               content_type="application/json")
        send = lambda: route.fulfill(body=response.data, status=response.status_code,
                                     content_type=response.content_type)
        if request.method == "POST" and not held:
            held.append(send)
        else:
            send()

    page.route("**/*", serve)
    page.goto("https://demo.test/")
    field = page.locator("#q")
    field.fill("Choose an option")
    page.fill("#o", "Tea, Coffee")
    button = page.get_by_role("button", name="Create poll", exact=True)
    with page.expect_request("**/api/polls"):
        button.press("Enter")
    expect(button).to_be_disabled()
    field.fill("New draft")
    held[0]()
    expect(button).to_be_enabled()
    expect(field).to_have_value("New draft")
    page.get_by_placeholder("Your name").fill("Example")
    page.get_by_role("button", name="Vote for Tea").click()
    expect(page.locator("#list")).to_contain_text("100%")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors, errors
    print(width, "passed")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw, TemporaryDirectory() as directory:
        browser = pw.chromium.launch(channel="chrome")
        for width in (320, 390, 1280):
            check(browser, width, Path(directory) / f"{width}.db")
        browser.close()
