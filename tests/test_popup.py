import pytest
from playwright.sync_api import Error as PlaywrightError, sync_playwright

from app.browser import dismiss_popups

# The announcement opens on a delay and its backdrop covers the export button.
PAGE = """
<button id="export" onclick="document.title = 'exported'">Export</button>
<script>
  function announce() {
    document.body.insertAdjacentHTML('beforeend', `
      <div class="newFeature" style="position:fixed; inset:0; z-index:10"></div>
      <button id="closeFeaturePopup" style="position:fixed; top:200px; z-index:20">x</button>`);
    document.getElementById('closeFeaturePopup').onclick = () =>
      document.querySelectorAll('.newFeature, #closeFeaturePopup').forEach(e => e.remove());
  }
</script>
"""


@pytest.fixture
def page():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except PlaywrightError as exc:
            pytest.skip(f"Chromium is not available: {exc}")
        yield browser.new_page()
        browser.close()


def test_popup_blocking_the_export_button_is_closed(page):
    page.set_content(PAGE)
    page.evaluate("announce()")
    with pytest.raises(PlaywrightError):  # what happened before the fix
        page.click("#export", timeout=500)

    dismiss_popups(page)
    page.click("#export", timeout=5_000)
    assert page.title() == "exported"


def test_click_works_without_a_popup(page):
    page.set_content(PAGE)
    dismiss_popups(page)
    page.click("#export", timeout=5_000)
    assert page.title() == "exported"


def test_popup_that_opens_before_the_menu_choice_is_closed(page):
    page.set_content(PAGE)
    dismiss_popups(page)
    page.click("#export", timeout=5_000)
    page.evaluate("document.title = ''; announce()")
    page.click("#export", timeout=5_000)
    assert page.title() == "exported"
