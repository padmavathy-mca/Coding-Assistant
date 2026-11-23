
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright


SCREENSHOT_DIR = Path("history/browser_screenshots")
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# URL VALIDATION
# ==================================================

def validate_url(url: str):

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("Invalid website URL.")

    return url


# ==================================================
# BROWSER TEST EXECUTION
# ==================================================

def run_browser_test(url: str, steps: list):

    validate_url(url)

    results = []
    console_errors = []
    failed_requests = []

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=True)

        page = browser.new_page(
            viewport={
                "width": 1366,
                "height": 768
            }
        )

        page.set_default_timeout(10000)

        page.on(
            "console",
            lambda message: console_errors.append(message.text)
            if message.type == "error" else None
        )

        page.on(
            "requestfailed",
            lambda request: failed_requests.append(request.url)
        )

        try:

            # Open the initial website
            page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=20000
            )

            results.append({
                "action": "open_website",
                "status": "PASS",
                "details": f"Opened {url}"
            })

            # Execute browser actions
            for index, step in enumerate(steps, start=1):

                action = step.get("action")

                try:

                    if action == "navigate":

                        target_url = step.get("url", url)

                        validate_url(target_url)

                        # Restrict navigation to the original website.
                        original = urlparse(url)
                        target = urlparse(target_url)

                        if (
                            original.scheme != target.scheme
                            or original.hostname != target.hostname
                            or original.port != target.port
                        ):
                            raise ValueError("Navigation outside the original website is blocked.")

                        page.goto(
                            target_url,
                            wait_until="domcontentloaded",
                            timeout=20000
                        )
                    elif action == "click":

                        page.locator(
                            step["selector"]
                        ).click()

                    elif action == "fill":

                        page.locator(
                            step["selector"]
                        ).fill(step["value"])

                    elif action == "assert_text":

                        page.get_by_text(
                            step["text"],
                            exact=False
                        ).wait_for(
                            state="visible",
                            timeout=5000
                        )

                    elif action == "screenshot":

                        screenshot_path = (
                            SCREENSHOT_DIR /
                            f"browser_test_{index}.png"
                        )

                        page.screenshot(
                            path=str(screenshot_path),
                            full_page=True
                        )

                        results.append({
                            "action": action,
                            "status": "PASS",
                            "details": "Screenshot captured.",
                            "screenshot": str(screenshot_path)
                        })

                        continue

                    else:
                        raise ValueError(
                            f"Unsupported browser action: {action}"
                        )

                    results.append({
                        "action": action,
                        "status": "PASS",
                        "details": f"Step {index} completed."
                    })

                except Exception as error:

                    results.append({
                        "action": action,
                        "status": "FAIL",
                        "details": str(error)
                    })

        except Exception as error:

            results.append({
                "action": "open_website",
                "status": "FAIL",
                "details": str(error)
            })

        finally:
            browser.close()

    return {
        "results": results,
        "console_errors": console_errors,
        "failed_requests": failed_requests,
        "errors": []
    }
