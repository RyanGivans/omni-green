from pathlib import Path
from playwright.sync_api import sync_playwright

url = "http://127.0.0.1:8000/"
out = Path("qa-screenshots")
out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    for name, width, height in [("desktop", 1440, 900), ("mobile", 390, 844)]:
        page = browser.new_page(
            viewport={"width": width, "height": height},
            is_mobile=name == "mobile",
            has_touch=name == "mobile",
        )
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        for route, label in [
            ("", "landing"),
            ("exteriors/", "exteriors"),
            ("interiors/", "interiors"),
            ("exteriors/projects/", "exterior-projects"),
            ("interiors/projects/", "interior-projects"),
            ("interiors/contact/", "contact"),
            ("exteriors/services/lighting/", "lighting"),
            ("interiors/process/", "interior-process"),
            ("privacy/", "privacy"),
            ("contact/", "contact-chooser"),
        ]:
            page.goto(url + route, wait_until="domcontentloaded")
            page.locator("main").wait_for()
            assert (
                page.locator(".vista-credit").count() == 1
            ), f"Missing footer credit: {route}"
            if route.startswith("interiors/"):
                assert (
                    page.locator("a[href=\"tel:+14793018311\"]").count() > 0
                ), f"Missing interior phone: {route}"
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth+2"
            ), f"Horizontal overflow: {name} {route}"
            if route == "interiors/projects/":
                page.locator("[data-stage='0']").click()
                assert page.locator("[data-stage-panel='0']").is_visible()
                page.locator("[data-filter='details']").click()
                assert page.locator(
                    ".gallery-item[data-category='details']"
                ).first.is_visible()
                assert not page.locator(
                    ".gallery-item[data-category='finished']"
                ).first.is_visible()
            if route == "interiors/contact/":
                page.locator("input[name=Name]").fill("Test User")
                page.locator("input[name=Email]").fill("test@example.com")
                page.locator("input[name=Location]").fill("Test location")
                page.locator("select[name=Service]").select_option(
                    label="Interior Plant Design"
                )
                page.locator("textarea[name=Details]").fill("Website QA only")
                page.locator("button[type=submit]").click()
                assert (
                    "Nothing has been sent"
                    in page.locator("[data-form-status]").inner_text()
                )
            page.screenshot(path=str(out / f"{name}-{label}.png"), full_page=False)
        assert not errors, errors
        page.close()
    browser.close()
