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
    return (root / ("dist/uibms" + suffix)).read_text() + "\n" + (generated / ("uibms.wordpress" + suffix)).read_text() + "\n" + (generated / "test-fixtures" / ("pagination" + suffix)).read_text()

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
    <div class="wp-block-file"><a href="#details">Document</a><a id="download" class="wp-block-file__button wp-element-button" href="#details" download>Download</a></div>
    <nav class="pagination" aria-label="Native pagination"><ul><li><a id="native-page" href="#details">2</a></li><li><span id="native-current" aria-current="page">1</span></li></ul></nav>
    <nav class="wp-block-query-pagination" aria-label="Query pagination">
      <a class="wp-block-query-pagination-previous" href="#details">Previous</a>
      <div class="wp-block-query-pagination-numbers"><span class="page-numbers current" id="wp-current" aria-current="page">1</span><a id="wp-page" class="page-numbers" href="#details">2</a><span class="page-numbers dots">…</span><a class="page-numbers" id="preview-page">4</a><span class="page-numbers current" id="preview-current">5</span><a class="page-numbers" id="hidden-page" href="#details" hidden>3</a></div>
      <a class="wp-block-query-pagination-next" href="#details">Next</a>
    </nav>
    <nav class="wp-block-comments-pagination"><div class="wp-block-comments-pagination-numbers"><a id="comment-page" class="page-numbers" href="#details">2</a></div></nav>
    <form class="wp-block-search wp-block-search__button-outside">
      <label class="screen-reader-text" for="wp-search">Search</label>
      <div class="wp-block-search__inside-wrapper"><input type="search" class="wp-block-search__input" id="wp-search"><button type="submit" class="wp-block-search__button">Search</button></div>
    </form>
    <form class="wp-block-search wp-block-search__button-only"><div class="wp-block-search__inside-wrapper" id="search-owned"><input type="search" class="wp-block-search__input" aria-label="Search"><button>Open</button></div></form>
    <ul class="wp-block-social-links"><li class="wp-block-social-link wp-social-link"><a href="#details" aria-label="Example" id="social"><svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7"/></svg></a><a href="#details" id="hidden-social" hidden>Hidden link</a></li></ul>
    <ul class="wp-block-post-template" id="collection"><li>Post</li><li>Post 2</li></ul>
    <ul class="wp-block-term-template"><li>Term</li></ul>
    <ol class="wp-block-comment-template"><li>Comment<ol><li>Nested reply</li></ol></li></ol>
    <div class="wp-block-columns" style="display:grid;grid-template-columns:1fr 2fr"><div class="wp-block-column" id="column">First</div><div class="wp-block-column">Second</div></div>
    <div class="wp-block-accordion"><div class="wp-block-accordion-item"><h3 class="wp-block-accordion-heading"><button class="wp-block-accordion-heading__toggle" id="accordion" aria-expanded="false" aria-controls="panel"><span class="wp-block-accordion-heading__toggle-title">Heading</span><span class="wp-block-accordion-heading__toggle-icon" aria-hidden="true">+</span></button></h3><div id="panel" class="wp-block-accordion-panel" hidden>Content</div></div></div>
    <nav class="wp-block-navigation"><ul class="wp-block-navigation__container"><li><a href="#details">Menu item</a><button type="button" class="wp-block-navigation__submenu-icon" aria-label="Expand">+</button></li></ul></nav>
    <p class="screen-reader-text" id="ordinary-screen-reader-class">Not a mapped block descendant</p>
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
            style = """e => {
                const c = getComputedStyle(e);
                return ['paddingInlineStart','paddingInlineEnd','paddingBlockStart','borderRadius','borderTopWidth','minBlockSize','minInlineSize','backgroundColor','color','fontWeight'].map(k => c[k]);
            }"""
            for mapped, native in (("#download", "#native"), ("#wp-page", "#native-page"), ("#comment-page", "#native-page"), ("#wp-current", "#native-current")):
                actual, expected = [page.locator(s).evaluate(style) for s in (mapped,native)]
                assert actual == expected, (scoped, density, shape, direction, size, mapped, actual, expected)
            for mapped, native in (("#preview-page", "#native-page"), ("#preview-current", "#native-current")):
                actual, expected = [page.locator(s).evaluate(style) for s in (mapped, native)]
                assert actual == expected, (scoped, density, shape, direction, size, mapped, actual, expected)
            assert page.locator(".wp-block-query-pagination-numbers").evaluate("e => getComputedStyle(e).display") == "flex"
            assert page.locator(".wp-block-query-pagination-next").evaluate("e => getComputedStyle(e).display") == "grid"
            assert page.locator(".wp-block-query-pagination").evaluate("e => getComputedStyle(e).display") == "flex"
            assert page.locator(".wp-block-search__inside-wrapper").first.evaluate("e => getComputedStyle(e).display") == "flex"
            for selector in ("#wp-search", ".wp-block-search__button-outside button"):
                assert page.locator(selector).evaluate("e => e.getBoundingClientRect().height >= 44")
            assert page.locator(".wp-block-search__inside-wrapper").first.evaluate("e => e.scrollWidth <= e.clientWidth + 2")
            assert page.locator("#search-owned").evaluate("e => getComputedStyle(e).display") == "block"
            assert page.locator(".wp-block-search .screen-reader-text").evaluate("e => getComputedStyle(e).position") == "absolute"
            assert page.locator("#ordinary-screen-reader-class").evaluate("e => getComputedStyle(e).position") != "absolute"
            assert page.locator("#collection").evaluate("e => getComputedStyle(e).listStyleType") == "none"
            assert page.locator(".wp-block-comment-template ol").evaluate("e => parseFloat(getComputedStyle(e).paddingInlineStart)") > 0
            assert page.locator("#column").evaluate("e => getComputedStyle(e).minInlineSize") == "0px"
            assert page.locator("#social").evaluate("e => e.getBoundingClientRect().width >= 44 && e.getBoundingClientRect().height >= 44")
            assert page.locator("#accordion").evaluate("e => getComputedStyle(e).backgroundColor") == "rgba(0, 0, 0, 0)"
            assert page.locator("#hidden-page").evaluate("e => getComputedStyle(e).display") == "none"
            assert page.locator("#hidden-social").evaluate("e => getComputedStyle(e).display") == "none"
            assert page.locator("#panel").evaluate("e => getComputedStyle(e).display") == "none"
            assert page.locator(".wp-block-navigation__submenu-icon").evaluate("e => getComputedStyle(e).backgroundColor") == "rgba(0, 0, 0, 0)"
            page.locator("#wp-page").evaluate("e => e.style.borderRadius = '5px'")
            assert page.locator("#wp-page").evaluate("e => getComputedStyle(e).borderRadius") == "5px"
            if scoped:
                assert page.locator("#outside").evaluate("e => getComputedStyle(e).display") == "inline"
            page.locator("#wp").evaluate("e => e.style.borderRadius = '3px'")
            assert page.locator("#wp").evaluate("e => getComputedStyle(e).borderRadius") == "3px"
    browser.close()
    print("WordPress draft browser checks passed")
