"""Run in a disposable local database against a real HTTP server."""

import os, tempfile, subprocess, sys, time, urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

url = "http://127.0.0.1:5092"
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    with open(Path(tmp) / "server.log", "w") as log:
        server = subprocess.Popen(
            [sys.executable, "app.py"],
            env={
                **os.environ,
                "UPLOAD_DIR": tmp,
                "DB": tmp + "/state.db",
                "PORT": "5092",
            },
            stdout=log,
            stderr=log,
        )
        try:
            for i in range(100):
                try:
                    urllib.request.urlopen(url)
                    break
                except OSError:
                    time.sleep(0.2)
            browser = pw.chromium.launch()
            t = browser.new_page(viewport={"width": 1440, "height": 900})
            t.set_default_timeout(20000)
            errors = []
            t.on("pageerror", lambda e: errors.append(str(e)))
            t.on(
                "response", lambda r: errors.append(r.url) if r.status >= 400 else None
            )
            t.on(
                "dialog",
                lambda d: (
                    d.accept(d.default_value) if d.type == "prompt" else d.accept()
                ),
            )

            def click(name):
                t.get_by_text(name, exact=True).first.click()

            def nav(i):
                t.locator("nav button").nth(i).click()
                print(i, flush=True)

            t.goto(url)
            t.wait_for_selector(".six")
            assert t.evaluate("fmt('spend',10000000)") == "৳10.00M"
            t.select_option("#format", "South Asian")
            assert t.evaluate("fmt('spend',10000000)") == "৳1 crore"
            t.select_option("#format", "International")
            assert t.evaluate("fmt('spend',10000000)") == "৳10,000,000"
            t.select_option("#format", "Compact")
            click("Ask Analyst")
            click("Highest profit mechanism")
            t.wait_for_selector("#answer .note")
            t.keyboard.press("Escape")
            click("All brands")
            t.locator(".choices input[value=Velora]").check()
            click("Apply filters")
            t.wait_for_selector(".six")
            click("Reset")
            t.wait_for_selector(".six")
            nav(1)
            t.locator("tr[data-id]").first.click()
            t.wait_for_selector("dialog .chart")
            t.keyboard.press("Escape")
            nav(2)
            t.wait_for_selector("#prediction table")
            nav(3)
            t.wait_for_selector("input[type=range]")
            t.locator("input[type=range]").press("ArrowRight")
            click("Cannibalisation")
            nav(4)
            nav(5)
            nav(6)
            t.wait_for_selector("#incentive table")
            t.fill("#rate", "2")
            click("Calculate")
            nav(7)
            t.wait_for_selector("#experiment table, #experiment .chart")
            t.select_option("#kind", "Paired")
            t.wait_for_timeout(350)
            t.select_option("#kind", "Trial")
            t.wait_for_timeout(350)
            nav(8)
            for i, obj in enumerate(
                ["profit", "units", "households", "adoption", "clearance"]
            ):
                t.select_option("#objective", obj)
                click("Optimize Budget")
                t.wait_for_selector("#allocation table")
                if i < 2:
                    with t.expect_response("**/api/save"):
                        click("Save as Scenario")
            nav(9)
            t.wait_for_selector("text=Highest projected profit")
            t.reload()
            nav(9)
            t.wait_for_selector("text=Highest projected profit")
            nav(0)
            click("Export report")
            for name in ["Excel workbook", "Executive PDF", "Editable PowerPoint"]:
                with t.expect_download() as down:
                    click(name)
                assert down.value.path().stat().st_size > 2000
            t.keyboard.press("Escape")
            nav(10)
            for p in ["04*/invalid_dates.xlsx", "03*/02_*.xlsx"]:
                t.set_input_files("#upload", str(next(Path("test_files").glob(p))))
                click("Preview & validate")
                if p.startswith("04"):
                    t.wait_for_selector("text=Download errors")
                else:
                    click("Confirm replacement")
            t.wait_for_selector(".six")
            assert "9.50K" in t.locator(".six").inner_text()
            nav(10)
            click("Restore demonstration data")
            t.wait_for_selector(".six")
            assert "240 campaigns" in t.locator("#title").inner_text()
            print("browser errors", errors)
            assert not errors
        except:
            print(log.name, Path(log.name).read_text()[-2000:])
            raise
        finally:
            server.terminate()
            server.wait()
