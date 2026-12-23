"""Exercise the reviewer journey on a running production build."""
import shutil
import sys
from playwright.sync_api import sync_playwright, expect

base = sys.argv[1].rstrip("/")
with sync_playwright() as runtime:
    browser = runtime.chromium.launch(executable_path=shutil.which("chromium"))
    for width in (360, 390, 430):
        page = browser.new_page(viewport={"width": width, "height": 844}, has_touch=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.set_default_timeout(6500)
        page.goto(base + "/")
        ui = page.frame_locator("iframe")
        def tap(selector):
            ui.locator(selector).first.tap()
        tap(".intro button.primary")
        expect(ui.locator("article")).to_have_count(288)
        tap(".searchOpen")
        field = ui.locator("#phrase")
        field.fill("3 beds in Dubai Marina up to AED 2.3M")
        field.press("Enter")
        expect(ui.locator("article")).to_have_count(27)
        tap(".address")
        expect(ui.locator(".aboutHome")).to_contain_text("Generated for this prototype")
        tap(".propertyNav button")
        tap('.reviewBar button:has-text("Day 2")')
        expect(ui.locator(".returnPanel")).to_be_visible()
        tap(".returnPanel .primary")
        expect(ui.locator("article")).to_have_count(9)
        tap('.reviewBar button:has-text("Day 1")')
        tap(".intentPicker")
        tap('.quickMenu button:has-text("Invest")')
        tap(".address")
        expect(ui.locator(".market")).to_contain_text("Median annual rent")
        assert not errors, errors
        print(width, "passed")
        page.close()
    browser.close()
