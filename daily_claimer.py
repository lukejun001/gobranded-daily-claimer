"""
GoBranded Daily Claimer
Login to GoBranded and complete the daily poll reward.
Credentials are loaded from environment variables or a .env file.
"""
import os
import sys

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

load_dotenv()


def print_points_balance(page):
    page.goto("https://surveys.gobranded.com/members")
    page.wait_for_timeout(2000)

    selectors = [
        ".my-points-value",
        ".points-balance-value",
        "a[href*='my-points'] .badge",
        "#my-points",
        "[class*='points-value']",
        "[class*='my-points']",
    ]

    for selector in selectors:
        try:
            el = page.locator(selector)
            if el.count() > 0 and el.first.is_visible():
                print(f"[POINTS] Current balance: {el.first.inner_text().strip()}")
                return
        except Exception:
            pass

    # Fallback: find the MY POINTS section via JS
    result = page.evaluate("""
        const labels = Array.from(document.querySelectorAll('*'));
        const label = labels.find(el => el.innerText && el.innerText.trim() === 'MY POINTS');
        if (label) {
            const parent = label.closest('div');
            if (parent) {
                for (let el of parent.querySelectorAll('*')) {
                    if (/^\\d+$/.test(el.innerText.trim())) return el.innerText.trim();
                }
            }
        }
        return null;
    """)

    if result:
        print(f"[POINTS] Current balance: {result}")
    else:
        print("[POINTS] Could not detect points balance")


def main():
    email = os.environ.get("GOBRANDED_EMAIL")
    password = os.environ.get("GOBRANDED_PASSWORD")

    if not email or not password:
        print("[ERROR] Missing credentials. Add them to a .env file or set:", file=sys.stderr)
        print("  GOBRANDED_EMAIL=your_email@example.com", file=sys.stderr)
        print("  GOBRANDED_PASSWORD=your_password", file=sys.stderr)
        sys.exit(1)

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False, slow_mo=80)
        page = browser.new_context().new_page()

        # --- Step 1: Login ---
        print("\n=== STEP 1: LOGIN ===")
        page.goto("https://surveys.gobranded.com/users/login/")
        page.get_by_label("Email").fill(email)
        page.get_by_label("Password").fill(password)
        page.get_by_role("button", name="Sign in", exact=True).click()

        try:
            page.wait_for_selector(".survey-card, #PollDashboardForm", timeout=10_000)
            print("[LOGIN] Logged in successfully")
        except PlaywrightTimeout:
            print("[LOGIN] Dashboard slow to load, continuing...")

        # --- Step 2: Close popups ---
        print("\n=== STEP 2: CLOSE POPUPS ===")
        for sel in ["button:has-text('×')", "button:has-text('Close')", ".modal-close", ".popup-close"]:
            try:
                popup = page.locator(sel)
                if popup.count() > 0 and popup.first.is_visible():
                    popup.first.click()
                    page.wait_for_timeout(300)
                    print(f"[POPUP] Closed: {sel}")
            except Exception:
                pass

        # --- Step 3: Daily poll ---
        print("\n=== STEP 3: DAILY POLL ===")
        poll_form = page.locator("#PollDashboardForm")

        if poll_form.count() == 0:
            print("[POLL] No poll found today.")
        elif page.locator(".response-msg").is_visible():
            print("[POLL] Already claimed today's reward.")
        else:
            options = poll_form.locator("input.check-input")
            if options.count() == 0:
                print("[POLL] No poll options found.")
            else:
                print("[POLL] Selecting first option...")
                options.first.click(force=True)
                page.wait_for_timeout(300)
                poll_form.locator("input.submit-poll").first.click(force=True)
                page.wait_for_timeout(1000)
                print("[POLL] Daily reward claimed!")

        # --- Step 4: Show points balance ---
        print("\n=== STEP 4: POINTS BALANCE ===")
        print_points_balance(page)

        print("\n=== DONE — press ENTER to close ===")
        input()
        browser.close()


if __name__ == "__main__":
    main()
