#!/usr/bin/env python3
"""Take full-page screenshot of the HTML report."""
from playwright.sync_api import sync_playwright
import math
import os

def take_screenshots():
    chromium_path = '/root/.cache/ms-playwright/chromium-1194/chrome-linux/chrome'

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chromium_path)
        page = browser.new_page(viewport={'width': 1200, 'height': 900})
        report_path = os.path.abspath('report.html')
        page.goto(f'file://{report_path}')
        page.wait_for_load_state('networkidle')

        # Get full page height
        full_height = page.evaluate('document.body.scrollHeight')
        viewport_height = 900

        if full_height <= viewport_height * 1.5:
            page.screenshot(path='cucumber-report.png', full_page=True)
            print('Saved: cucumber-report.png')
        else:
            num_pages = math.ceil(full_height / viewport_height)
            for i in range(num_pages):
                y = i * viewport_height
                page.evaluate(f'window.scrollTo(0, {y})')
                page.wait_for_timeout(200)
                page.screenshot(path=f'cucumber-report-{i+1}.png')
                print(f'Saved: cucumber-report-{i+1}.png')

        browser.close()

if __name__ == '__main__':
    take_screenshots()
