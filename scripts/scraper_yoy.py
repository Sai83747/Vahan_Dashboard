import pandas as pd
import re
import time
from playwright.sync_api import sync_playwright, TimeoutError

def slugify(text):
    return re.sub(r'[^a-z0-9_]+', '_', text.lower()).strip('_')

CATEGORY_CONFIG = {
    'vchgroupTable:selectCatgGrp_2': {  # FOUR WHEELER first
        'name': 'FOUR WHEELER',
        'headers': ['S No', 'Vehicle Class', '4WIC', 'LMV', 'MMV', 'HMV', 'TOTAL']
    },
    'vchgroupTable:selectCatgGrp_0': {  # TWO WHEELER second
        'name': 'TWO WHEELER',
        'headers': ['S No', 'Vehicle Class', '2WIC', '2WN', '2WT', 'TOTAL']
    },
    'vchgroupTable:selectCatgGrp_1': {  # THREE WHEELER last
        'name': 'THREE WHEELER',
        'headers': ['S No', 'Vehicle Class', '3WN', '3WT', 'TOTAL']
    }
}

def scrape_and_summarize(page, expected_headers):
    try:
        body_div_selector = "div.ui-datatable-scrollable-body"
        page.wait_for_selector(body_div_selector, state='visible', timeout=15000)

        rows = page.locator(f"{body_div_selector} tbody tr").all()
        all_rows_data = []

        for row in rows:
            cells = row.locator("td").all_inner_texts()
            if len(cells) == len(expected_headers):
                all_rows_data.append([cell.strip() for cell in cells])

        if not all_rows_data:
            print("      - ⚠️ No valid data rows found for this category.")
            return None

        df = pd.DataFrame(all_rows_data, columns=expected_headers)
        numeric_cols = expected_headers[2:]  # Skip first two columns

        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col].str.replace(',', ''), errors='coerce').fillna(0)

        summary = df[numeric_cols].sum().to_dict()
        return summary

    except Exception as e:
        print(f"      - ❌ Error: {e}")
        return None

def run(playwright):
    YEAR_MAPPING = {f'selectedYear_{i}': f"{2026-i}-{2027-i}" for i in range(1, 25)}  # Up to 2002-2003
    OUTPUT_FILENAME = "vahan_master_summary.csv"
    LOADER_SELECTOR = 'div.ui-blockui-document'
    REFRESH_BUTTON_SELECTOR = "button:has-text('Refresh')"

    all_summaries = []

    browser = playwright.chromium.launch(headless=False, slow_mo=50)
    context = browser.new_context(user_agent="Mozilla/5.0")
    page = context.new_page()

    try:
        print("➡️ Navigating to URL...")
        page.goto("https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml", timeout=90000)
        page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=60000)

        print("\n➡️ Setting Year Type to 'Financial Year'...")
        page.locator("label#selectedYearType_label").click()
        page.locator("li#selectedYearType_1").click()
        page.locator(REFRESH_BUTTON_SELECTOR).first.click()
        page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=30000)

        # ✅ Sequential: For each year, go through all categories
        for year_id, year_text in YEAR_MAPPING.items():
            try:
                print(f"\n=============================")
                print(f"▶️ Year: {year_text}")
                print(f"=============================")

                # ✅ Select year with retries
                success = False
                for attempt in range(3):
                    try:
                        page.locator("label#selectedYear_label").click()
                        time.sleep(1)
                        page.locator(f"li#{year_id}").click(timeout=10000)
                        success = True
                        break
                    except TimeoutError:
                        print(f"      - Attempt {attempt + 1} to select year failed.")
                        time.sleep(2)
                if not success:
                    continue

                # ✅ Refresh after year selection
                page.locator(REFRESH_BUTTON_SELECTOR).first.click()
                page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=45000)
                time.sleep(1)

                # ✅ Loop through categories for this year
                for cat_id, config in CATEGORY_CONFIG.items():
                    print(f"\n   ▶️ Processing Category: {config['name']}")
                    try:
                        # ✅ Select category (NO REFRESH after this)
                        cat_selected = False
                        for attempt in range(3):
                            try:
                                page.locator("label#vchgroupTable\\:selectCatgGrp_label").click()
                                time.sleep(1)
                                page.locator(f"li#{cat_id.replace(':', '\\:')}").click(timeout=10000)
                                time.sleep(1.5)

                                # ✅ Validate category
                                selected_cat = page.locator("label#vchgroupTable\\:selectCatgGrp_label").inner_text().strip()
                                if config['name'] in selected_cat:
                                    cat_selected = True
                                    break
                                else:
                                    print(f"      ❌ Category mismatch: got {selected_cat}")
                            except TimeoutError:
                                print(f"      - Attempt {attempt + 1} to select category failed.")
                            time.sleep(2)

                        if not cat_selected:
                            print(f"      ❌ Could not select category: {config['name']}")
                            continue

                        # ✅ Wait for loader to finish updating after category selection
                        page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=45000)
                        time.sleep(2)

                        # ✅ Scrape data
                        summary_data = scrape_and_summarize(page, config['headers'])
                        if summary_data:
                            summary_data['Year'] = year_text
                            summary_data['Main Category'] = config['name']
                            all_summaries.append(summary_data)
                            print(f"      ✅ Summary: {summary_data}")
                        else:
                            print(f"      ⚠️ No data for {config['name']} in {year_text}")

                    except Exception as cat_error:
                        print(f"   ❌ Error for category {config['name']}: {cat_error}")

            except Exception as year_error:
                print(f"   ❌ Error for year {year_text}: {year_error}")
                page.reload(wait_until="load", timeout=60000)

    finally:
        if all_summaries:
            df = pd.DataFrame(all_summaries).fillna(0)
            cols_order = ['Year', 'Main Category'] + [col for col in df.columns if col not in ['Year', 'Main Category']]
            df = df[cols_order]
            df.to_csv(OUTPUT_FILENAME, index=False)
            print(f"\n✅ File saved: {OUTPUT_FILENAME}")
        else:
            print("\n❌ No data collected.")
        if browser.is_connected():
            browser.close()

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
