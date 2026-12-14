import os
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
folder = root / "test-results"
folder.mkdir(exist_ok=True)
url = os.getenv("APP_URL", "http://127.0.0.1:8210")
if "--standalone" in sys.argv:
    import time
    from threading import Thread

    import uvicorn

    sys.path.insert(0, str(root / "services"))
    os.environ["DATABASE_URL"] = "sqlite:///" + (folder / "browser.db").as_posix()
    server = uvicorn.Server(
        uvicorn.Config("earth.api:app", port=18210, log_level="warning")
    )
    worker = Thread(target=server.run, daemon=True)
    worker.start()
    for _ in range(300):
        if server.started:
            break
        time.sleep(0.1)
    assert server.started
    url = "http://127.0.0.1:18210"
with sync_playwright() as pw:
    path = Path.home() / "AppData/Local/ms-playwright/chromium_headless_shell-1208"
    binary = (
        next(path.rglob("chrome-headless-shell.exe"), None) if path.exists() else None
    )
    browser = pw.chromium.launch(
        executable_path=str(binary) if binary else None,
        args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
    )
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.on(
        "console",
        lambda m: (
            print(m.type, m.text[:300], flush=True)
            if m.type in ("warning", "error")
            else None
        ),
    )
    errors = []
    page.on("pageerror", lambda m: errors.append(str(m)))
    page.on(
        "response",
        lambda r: print(r.status, r.url[:130], flush=True) if r.status >= 400 else None,
    )
    page.goto(url, timeout=90000)
    page.locator(".event").first.wait_for(timeout=50000)
    page.wait_for_timeout(2500)
    print(page.locator("body").inner_text()[:600], flush=True)
    page.screenshot(path=folder / "desktop.png", timeout=60000)
    if "quick" in sys.argv:
        sys.exit(0)
    expect(page.locator(".viewer canvas")).to_have_count(1)
    page.locator(".event").first.click()
    expect(page.get_by_text("Open USGS record")).to_be_visible()
    page.get_by_role("switch", name="Population density").click()
    page.wait_for_timeout(8500)
    page.screenshot(path=folder / "density.png")
    print(page.url, flush=True)
    page.reload()
    expect(page.get_by_text("Open USGS record")).to_be_visible(timeout=50000)
    page.get_by_role("switch", name="Population density").click()
    page.get_by_role("combobox", name="Search countries").fill("Japan")
    page.keyboard.press("Enter")
    expect(page.locator(".profile h2")).to_have_text("Japan")
    page.get_by_label("Event time window").select_option("1")
    page.get_by_label("Minimum magnitude").select_option("6")
    page.get_by_label("Share view").click()
    expect(page.locator("dialog input")).to_have_value(page.url)
    page.keyboard.press("Escape")
    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(url)
    page.wait_for_timeout(6500)
    page.screenshot(path=folder / "mobile.png")
    page.get_by_role("button", name="Layers", exact=True).click()
    page.get_by_role("switch", name="Temperature").click()
    page.get_by_label("Climate period").select_option("1961-1990")
    page.wait_for_timeout(1300)
    page.screenshot(path=folder / "temperature.png")
    page.get_by_role("switch", name="Conflicts").click()
    expect(page.locator(".extra")).to_contain_text("4 worldwide")
    page.get_by_role("switch", name="Trade routes").click()
    expect(page.locator(".extra")).to_contain_text("China")
    page.get_by_label("Trade display").select_option("Jakarta–Singapore")
    expect(page.locator(".extra")).to_contain_text("964 km")
    page.get_by_role("switch", name="Wildfires & storms").click()
    expect(page.get_by_label("Hazard category")).to_have_value("wildfires")
    assert not errors, errors
    browser.close()
