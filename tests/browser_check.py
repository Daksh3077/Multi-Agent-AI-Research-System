"""Run against a local Streamlit server: python tests/browser_check.py."""
import json
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
checks = {}
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto("http://localhost:8521")
    expect(page.get_by_role("heading", name="From a question to a sourced report")).to_be_visible()
    checks["desktop_load"] = True
    button = page.get_by_role("button", name="Research topic", exact=True)
    button.click()
    expect(page.get_by_text("Enter a research topic", exact=True)).to_be_visible()
    checks["blank_input_validation"] = True
    colors = button.locator("p").evaluate("""element => {
        const button = element.closest('button');
        return [getComputedStyle(element).color, getComputedStyle(button).backgroundColor];
    }""")
    def luminance(color):
        values = [int(v.strip()) / 255 for v in color[4:-1].split(",")]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
        return sum(v * w for v, w in zip(linear, [0.2126, 0.7152, 0.0722]))
    lights = sorted(luminance(color) for color in colors)
    contrast = (lights[1] + 0.05) / (lights[0] + 0.05)
    assert contrast >= 4.5, (colors, contrast)
    checks["primary_button_text_contrast"] = round(contrast, 2)
    page.screenshot(path=str(root / "after-desktop.png"), full_page=True)
    page.set_viewport_size({"width": 390, "height": 844})
    page.screenshot(path=str(root / "after-mobile.png"), full_page=True)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    checks["mobile_no_overflow"] = True
    assert not errors, errors
    checks["no_javascript_errors"] = True
    browser.close()
(root / "browser-results.json").write_text(
    json.dumps({"mode": "real browser, no model calls", "checks": checks}, indent=2),
    encoding="utf-8",
)
print(json.dumps(checks))
