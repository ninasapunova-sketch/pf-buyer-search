"""Run with Python Playwright and Chromium against a local Next app."""
import shutil,sys
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which("chromium"))
    page=browser.new_page(viewport={"width":390,"height":844},has_touch=True)
    page.set_default_timeout(9000)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.route("**/photos/**",lambda r:r.abort())
    page.goto(sys.argv[1].rstrip("/")+"/buyer/index.html?inventory=shared")
    page.wait_for_selector("article")
    page.get_by_role("button",name="Activity",exact=True).click()
    page.get_by_role("button",name="Hidden homes").click()
    assert page.locator("main h2").inner_text()=="Hidden homes · 0"
    page.get_by_text("Back to results",exact=True).click()
    page.evaluate("apply({...fresh,places:'Dubai Marina'})")
    mag=page.locator("article").filter(has_text="MAG 218").filter(has_text="2,200,000").first
    mag.scroll_into_view_if_needed()
    page.wait_for_function("i=>i.naturalWidth===668",arg=mag.locator("img").first.element_handle())
    page.evaluate("chooseMode('Buy');apply({...fresh, places:'Dubai Marina',k:'Prefer open'})")
    card=page.locator('article').filter(has_text='Marina Wharf 2').filter(has_text='1,889,000').first
    card.scroll_into_view_if_needed()
    card.locator('.address').click()
    images=page.locator('.propertyScroll img')
    assert images.count()==3
    for img in images.all():
        img.evaluate('i=>i.loading="eager"')
        page.wait_for_function("i=>i.src.startsWith('data:image/jpeg')&&i.naturalWidth>500",arg=img.element_handle())
    assert not errors,errors
    browser.close()
