"""Browser regression for experimental WordPress selector adapter.
Run npm --prefix tools run build:wordpress first.
"""
import argparse
from itertools import product
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--browser", choices=("chromium", "firefox", "webkit"), default="chromium")
parser.add_argument("--executable")
args = parser.parse_args()
generated = root / "extensions/wordpress/generated"

def css(scoped):
    suffix = ".scoped.min.css" if scoped else ".min.css"
    return (root / ("dist/uibms" + suffix)).read_text() + "\n" + (generated / ("uibms.wordpress" + suffix)).read_text()

def fixture():
    return """
    <div class="wp-block-buttons">
      <div class="wp-block-button"><a id="wp" class="wp-block-button__link wp-element-button" href="#details">Continue</a></div>
      <div class="wp-block-button"><button id="native" type="button">Continue</button></div>
    </div>
    <div class="wp-block-buttons is-layout-grid" id="owned" style="display:grid"></div>
    <div class="wp-block-buttons" id="hidden" hidden></div>
    <figure class="wp-block-table"><table><tbody><tr><td>Content</td></tr></tbody></table></figure>
    <details class="wp-block-details" id="details"><summary>Details</summary><p>Content</p></details>
    """

with sync_playwright() as p:
    browser = getattr(p, args.browser).launch(**({"executable_path": args.executable} if args.executable else {}))
    page = browser.new_page(viewport={"width": 480, "height": 700}, reduced_motion="reduce")
    for scoped in (False, True):
        for density, shape, direction, size in product(
            ("compact", "default", "spacious"), ("sharp", "soft", "organic"), ("ltr", "rtl"), (12, 24)
        ):
            page.set_content(f'<style>{css(scoped)}</style><a id="outside" class="wp-block-button__link" href="#details">Outside</a>'
                             f'<main {"data-uibms" if scoped else ""} data-density="{density}" data-shape="{shape}" dir="{direction}" '
                             f'style="font-size:{size}px;inline-size:280px">{fixture()}</main>')
            a, b = [page.locator(s).evaluate("""e => {
                const c = getComputedStyle(e);
                return ['paddingInlineStart','paddingInlineEnd','borderRadius','borderTopWidth','minBlockSize','backgroundColor','color','fontSize'].map(k => c[k]);
            }""") for s in ("#wp", "#native")]
            assert a == b, (scoped, density, shape, direction, size, a, b)
            assert page.locator(".wp-block-buttons").first.evaluate("e => getComputedStyle(e).display") == "flex"
            assert page.locator("#owned").evaluate("e => getComputedStyle(e).display") == "grid"
            assert page.locator("#hidden").evaluate("e => getComputedStyle(e).display") == "none"
            assert page.locator("#wp").evaluate("e => e.getBoundingClientRect().width <= e.closest('main').getBoundingClientRect().width")
            assert page.locator(".wp-block-table").evaluate("e => getComputedStyle(e).overflowX") == "auto"
            if scoped:
                assert page.locator("#outside").evaluate("e => getComputedStyle(e).display") == "inline"
            page.locator("#wp").evaluate("e => e.style.borderRadius = '3px'")
            assert page.locator("#wp").evaluate("e => getComputedStyle(e).borderRadius") == "3px"
    browser.close()
    print("WordPress draft browser checks passed")
