"""Run with Python Playwright and Chromium against the bundled snapshot.
Start the configured Next app, then run python check-search.py http://localhost:3000.
"""
import shutil
import sys

from playwright.sync_api import sync_playwright


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.goto(sys.argv[1].rstrip("/") + "/buyer/index.html?inventory=shared")
    field = page.locator("#phrase")

    def tap(selector):
        page.locator(selector).first.click()

    def start(text):
        page.reload()
        tap(".searchOpen")
        field.fill(text)

    page.wait_for_selector("article")
    for selector in [".intentPicker", ".sortControl", '.chips button:has-text("Property type")']:
        tap(selector)
        assert page.locator(".quickMenu").is_visible()
        tap(selector)
        assert not page.locator(".quickMenu").is_visible()
    category = page.locator('.chips button:has-text("Residential")')
    category.click()
    page.locator(".chips").evaluate("el=>el.scrollLeft+=80")
    page.wait_for_function("""() => {
        const m = document.querySelector('.quickMenu.category')
        const b = [...document.querySelectorAll(".chips button")].find(el=>el.innerText.includes("Residential")).getBoundingClientRect()
        return m && Math.abs(m.getBoundingClientRect().left + parseFloat(m.style.getPropertyValue('--tip')) - b.left - b.width / 2)<3
    }""")
    category.click()
    page.locator(".chips").evaluate("el=>el.scrollLeft=0")
    tap(".bookmark")
    assert page.locator(".bookmark").get_attribute("aria-pressed") == "true"
    tap(".sortControl")
    tap('.quickMenu button:has-text("Newest")')
    assert "Newest" in page.locator(".sortControl").inner_text()
    tap(".notice button")
    assert "Best match" in page.locator(".sortControl").inner_text()
    tap('.chips button:has-text("Bedrooms")')
    tap('.quickMenu button:has-text("2 beds")')
    assert "75 properties" in page.locator(".count").inner_text()
    tap('.quickMenu button:has-text("3 beds")')
    assert page.locator('.quickMenu button[aria-pressed=true]').count() == 2
    tap('.chips button:has-text("2–3 beds")')
    assert not page.locator(".quickMenu").is_visible()
    tap('.chips button:has-text("2–3 beds")')
    tap('.quickMenu button:has-text("3 beds")')
    tap('.chips button:has-text("Property type")')
    assert page.locator(".quickMenu.property").bounding_box()["y"] > 60
    assert page.locator("article").count() == 75
    page.mouse.click(10, 350)
    tap(".notice button")
    assert page.locator("article").count() == 108
    assert page.locator(".searchOpen .searchSpark").is_visible()
    tap('.chips button:has-text("Price")')
    tap(".priceSheet .row button")
    price = page.locator('.chips button:has-text("Price")').first
    assert price.evaluate("el=>getComputedStyle(el).outlineStyle") == "none"
    price.click()
    page.locator('[aria-label="Maximum AED"]').fill("2300000")
    assert page.locator(".priceSheet .primary").is_enabled()
    tap(".priceSheet .primary")
    assert page.locator("article").count() < 108
    tap('.chips button:has-text("Property type")')
    tap('.quickMenu button:has-text("Villa")')
    assert page.locator("article").count() == 0
    tap(".intentPicker")
    tap('.quickMenu button:has-text("Rent")')
    assert "properties for sale" in page.locator(".saleOnly").inner_text()
    tap(".saleOnly .primary")
    assert page.locator(".intentPicker").inner_text()=="Buy"

    for query, count in [
        ("3 beds in Dubai Marina up to AED 2.3M", 27),
        ("Dubai Marina 3br apartment up to 2.3m", 27),
        ("Off-plan in Dubai Marina", 0),
        ("JLT", 0),
    ]:
        start(query)
        field.press("Enter")
        page.locator("dialog").wait_for(state="hidden", timeout=4000)
        assert page.locator("article").count() == count, query
    browser.close()
