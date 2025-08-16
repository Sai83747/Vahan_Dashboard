# import pandas as pd
# import os
# import traceback
# import time
# from playwright.sync_api import sync_playwright, TimeoutError
# from io import StringIO

# def get_table_data_as_df(page):
#     """Scrapes the entire visible table using pandas.read_html."""
#     try:
#         table_container = page.locator("#groupingTable")
#         table_container.wait_for(state='visible', timeout=10000)
#         table_html = table_container.inner_html()

#         dfs = pd.read_html(StringIO(table_html), flavor='lxml')
#         if dfs:
#             return dfs[0]
#         return None
#     except Exception as e:
#         print(f"      - ⚠️ Could not parse table: {e}")
#         return None

# def wait_for_loader_to_disappear(page):
#     """Waits for the loading overlay to disappear."""
#     try:
#         page.wait_for_selector('div.ui-blockui-document', state='hidden', timeout=30000)
#         time.sleep(1)  # small buffer
#     except TimeoutError:
#         print("      - ⚠️ Loader did not disappear in time.")

# def wait_for_table_data(page):
#     """Wait until table has more than 1 row or timeout."""
#     try:
#         page.wait_for_function(
#             """() => {
#                 const table = document.querySelector('#groupingTable tbody');
#                 return table && table.rows.length > 1;
#             }""",
#             timeout=8000
#         )
#     except:
#         pass  # Will be handled as "No data"

# def process_monthly_data(df, year, month):
#     """Takes a single month's DF, cleans it, and returns summed row."""
#     if df is None or df.empty:
#         return None

#     # Flatten if MultiIndex
#     if isinstance(df.columns, pd.MultiIndex):
#         df.columns = ['_'.join([str(c).strip() for c in col if c]) for col in df.columns]

#     # Normalize names
#     df.columns = [col.strip().upper().replace(' ', '_') for col in df.columns]

#     # Drop any VEHICLE_CLASS columns
#     df = df[[c for c in df.columns if 'VEHICLE_CLASS' not in c]]

#     # Convert all remaining to numeric
#     for col in df.columns:
#         df[col] = df[col].astype(str).str.replace(',', '', regex=True)
#         df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

#     # Sum all columns
#     sums = df.sum(numeric_only=True).to_dict()

#     # Add Year, Month to the dict
#     sums['YEAR'] = year
#     sums['MONTH'] = month

#     return sums

# def save_to_csv(data, filename):
#     """Appends data to CSV file incrementally."""
#     df = pd.DataFrame([data])
#     file_exists = os.path.isfile(filename)
#     if file_exists:
#         df.to_csv(filename, mode='a', header=False, index=False)
#     else:
#         df.to_csv(filename, mode='w', header=True, index=False)

# def run(playwright):
#     YEARS_TO_SCRAPE = [str(year) for year in range(2025, 2001, -1)]
#     MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
#               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

#     OUTPUT_FILENAME = "vahan_monthly_summary.csv"
#     LOADER_SELECTOR = 'div.ui-blockui-document'

#     browser = playwright.chromium.launch(headless=False, slow_mo=50)
#     context = browser.new_context(user_agent="Mozilla/5.0")
#     page = context.new_page()

#     try:
#         print("➡️ Navigating to URL...")
#         page.goto("https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml", timeout=90000)
#         page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=60000)

#         print("\n➡️ Setting up axes...")
#         page.locator("label#xaxisVar_label").click()
#         page.locator("#xaxisVar_panel").wait_for(state='visible', timeout=10000)
#         page.locator("li#xaxisVar_0").click()
#         print("✅ Axes set to Vehicle Class vs Vehicle Category.")

#         for year in YEARS_TO_SCRAPE:
#             print(f"\n▶️ Processing Year: {year}")

#             success = False
#             for attempt in range(3):
#                 try:
#                     page.locator("label#selectedYear_label").click()
#                     year_panel = page.locator("#selectedYear_panel")
#                     year_panel.wait_for(state='visible', timeout=10000)
#                     year_panel.locator(f"li[data-label='{year}']").click(timeout=5000)
#                     success = True
#                     print(f"   - ✅ Selected year on attempt {attempt + 1}.")
#                     break
#                 except Exception:
#                     print(f"   - ⚠️ Attempt {attempt + 1} failed. Retrying...")
#                     if page.locator("#selectedYear_panel").is_visible():
#                         page.locator("label#selectedYear_label").click()
#                     time.sleep(2)
#             if not success:
#                 print(f"   - ❌ Skipping {year}.")
#                 continue

#             wait_for_loader_to_disappear(page)  # ✅ no refresh here

#             for month in MONTHS:
#                 try:
#                     print(f"    - Selecting month: {month}")

#                     month_success = False
#                     for month_attempt in range(3):
#                         try:
#                             page.locator("label#groupingTable\\:selectMonth_label").click()
#                             month_panel = page.locator("#groupingTable\\:selectMonth_panel")
#                             month_panel.wait_for(state='visible', timeout=10000)
#                             month_panel.locator(f"li[data-label='{month}']").click(timeout=5000)
#                             month_success = True
#                             break
#                         except Exception:
#                             print(f"      - ⚠️ Month selection attempt {month_attempt + 1} failed.")
#                             if page.locator("#groupingTable\\:selectMonth_panel").is_visible():
#                                 page.locator("label#groupingTable\\:selectMonth_label").click()
#                             time.sleep(1)

#                     if not month_success:
#                         raise Exception("All month selection attempts failed.")

#                     wait_for_loader_to_disappear(page)
#                     wait_for_table_data(page)  # ✅ ensure table is populated

#                     # Get table data and process
#                     month_df = get_table_data_as_df(page)
#                     if month_df is not None and not month_df.empty:
#                         month_summary = process_monthly_data(month_df, year, month)
#                         if month_summary:
#                             save_to_csv(month_summary, OUTPUT_FILENAME)
#                             print(f"      ✅ {month} {year} processed & saved.")
#                         else:
#                             print(f"      ⚠️ No data for {month} {year}")
#                     else:
#                         print(f"      ⚠️ No data for {month} {year}")

#                 except Exception as month_error:
#                     print(f"    - ⚠️ Could not process month {month}. Error: {month_error}")

#     except Exception as e:
#         print(f"\n\n❌ A SCRIPT-LEVEL ERROR OCCURRED: {e}")
#         traceback.print_exc()
#         page.screenshot(path="fatal_script_error.png")

#     finally:
#         print("\n🎉 Script execution finished.")
#         if 'browser' in locals() and browser.is_connected():
#             browser.close()

# if __name__ == "__main__":
#     with sync_playwright() as playwright:
#         run(playwright)
# import pandas as pd
# import os
# import traceback
# import time
# from playwright.sync_api import sync_playwright, TimeoutError

# def wait_for_loader_to_disappear(page):
#     """Waits for the loading overlay to disappear."""
#     try:
#         page.wait_for_selector('div.ui-blockui-document', state='hidden', timeout=30000)
#         time.sleep(1)  # small buffer
#     except TimeoutError:
#         print("      - ⚠️ Loader did not disappear in time.")

# def wait_for_table_data(page):
#     """Wait until table has more than 1 row or timeout."""
#     try:
#         page.wait_for_function(
#             """() => {
#                 const table = document.querySelector('div.ui-datatable-scrollable-body tbody');
#                 return table && table.rows.length > 1;
#             }""",
#             timeout=8000
#         )
#     except:
#         pass  # Will be handled as "No data"

# def scrape_and_summarize(page, year=None, month=None):
#     """
#     Auto-detect headers and sum numeric columns from the visible table.
#     """
#     try:
#         body_div_selector = "div.ui-datatable-scrollable-body"
#         head_div_selector = "div.ui-datatable-scrollable-header"
        
#         # Wait for table to be visible
#         page.wait_for_selector(body_div_selector, state='visible', timeout=15000)

#         # 1️⃣ Get headers dynamically
#         header_cells = page.locator(f"{head_div_selector} thead tr th").all_inner_texts()
#         headers = [h.strip() for h in header_cells if h.strip()]
#         if not headers:
#             print(f"      - ⚠️ Could not read headers for {month} {year}.")
#             return None

#         # 2️⃣ Extract body rows
#         rows = page.locator(f"{body_div_selector} tbody tr").all()
#         all_rows_data = []

#         for row in rows:
#             cells = row.locator("td").all_inner_texts()
#             cells = [c.strip() for c in cells]

#             # Skip empty/grouping rows
#             if not any(cells):
#                 continue
#             if all(c == '' for c in cells[1:]):
#                 continue

#             # Pad/truncate to match headers length
#             if len(cells) < len(headers):
#                 cells += [''] * (len(headers) - len(cells))
#             elif len(cells) > len(headers):
#                 cells = cells[:len(headers)]

#             all_rows_data.append(cells)

#         if not all_rows_data:
#             print(f"      - ⚠️ No valid data rows found for {month} {year}.")
#             return None

#         # 3️⃣ Make dataframe
#         df = pd.DataFrame(all_rows_data, columns=headers)

#         # Drop first col (category/class text) — keep only numbers
#         numeric_cols = [col for col in df.columns[1:]]

#         # Convert numeric columns
#         for col in numeric_cols:
#             df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce').fillna(0)

#         # 4️⃣ Summarize
#         summary = df[numeric_cols].sum().to_dict()
#         return summary

#     except Exception as e:
#         print(f"      - ❌ Error in scrape_and_summarize for {month} {year}: {e}")
#         return None

# def save_to_csv(data, filename):
#     """Appends data to CSV file incrementally."""
#     df = pd.DataFrame([data])
#     file_exists = os.path.isfile(filename)
#     if file_exists:
#         df.to_csv(filename, mode='a', header=False, index=False)
#     else:
#         df.to_csv(filename, mode='w', header=True, index=False)

# def run(playwright):
#     YEARS_TO_SCRAPE = [str(year) for year in range(2025, 2001, -1)]
#     MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
#               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

#     OUTPUT_FILENAME = "vahan_monthly_summary.csv"
#     LOADER_SELECTOR = 'div.ui-blockui-document'

#     browser = playwright.chromium.launch(headless=False, slow_mo=50)
#     context = browser.new_context(user_agent="Mozilla/5.0")
#     page = context.new_page()

#     try:
#         print("➡️ Navigating to URL...")
#         page.goto("https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml", timeout=90000)
#         page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=60000)

#         print("\n➡️ Setting up axes...")
#         page.locator("label#xaxisVar_label").click()
#         page.locator("#xaxisVar_panel").wait_for(state='visible', timeout=10000)
#         page.locator("li#xaxisVar_0").click()
#         print("✅ Axes set to Vehicle Class vs Vehicle Category.")

#         expected_headers = ["VEHICLE_CLASS", "4WIC", "2WT", "LMV", "HMV"]  # ✅ Adjust to match table

#         for year in YEARS_TO_SCRAPE:
#             print(f"\n▶️ Processing Year: {year}")

#             # Select Year
#             success = False
#             for attempt in range(3):
#                 try:
#                     page.locator("label#selectedYear_label").click()
#                     year_panel = page.locator("#selectedYear_panel")
#                     year_panel.wait_for(state='visible', timeout=10000)
#                     year_panel.locator(f"li[data-label='{year}']").click(timeout=5000)
#                     success = True
#                     print(f"   - ✅ Selected year on attempt {attempt + 1}.")
#                     break
#                 except Exception:
#                     print(f"   - ⚠️ Attempt {attempt + 1} failed. Retrying...")
#                     if page.locator("#selectedYear_panel").is_visible():
#                         page.locator("label#selectedYear_label").click()
#                     time.sleep(2)
#             if not success:
#                 print(f"   - ❌ Skipping {year}.")
#                 continue

#             wait_for_loader_to_disappear(page)  # ✅ no refresh here

#             for month in MONTHS:
#                 try:
#                     print(f"    - Selecting month: {month}")

#                     month_success = False
#                     for month_attempt in range(3):
#                         try:
#                             page.locator("label#groupingTable\\:selectMonth_label").click()
#                             month_panel = page.locator("#groupingTable\\:selectMonth_panel")
#                             month_panel.wait_for(state='visible', timeout=10000)
#                             month_panel.locator(f"li[data-label='{month}']").click(timeout=5000)
#                             month_success = True
#                             break
#                         except Exception:
#                             print(f"      - ⚠️ Month selection attempt {month_attempt + 1} failed.")
#                             if page.locator("#groupingTable\\:selectMonth_panel").is_visible():
#                                 page.locator("label#groupingTable\\:selectMonth_label").click()
#                             time.sleep(1)

#                     if not month_success:
#                         raise Exception("All month selection attempts failed.")

#                     wait_for_loader_to_disappear(page)
#                     wait_for_table_data(page)

#                     # ✅ Scrape and summarize table data
#                     month_summary = scrape_and_summarize(page, expected_headers)
#                     if month_summary:
#                         month_summary["YEAR"] = year
#                         month_summary["MONTH"] = month
#                         save_to_csv(month_summary, OUTPUT_FILENAME)
#                         print(f"      ✅ {month} {year} processed & saved.")
#                     else:
#                         print(f"      ⚠️ No data for {month} {year}")

#                 except Exception as month_error:
#                     print(f"    - ⚠️ Could not process month {month}. Error: {month_error}")

#     except Exception as e:
#         print(f"\n\n❌ A SCRIPT-LEVEL ERROR OCCURRED: {e}")
#         traceback.print_exc()
#         page.screenshot(path="fatal_script_error.png")

#     finally:
#         print("\n🎉 Script execution finished.")
#         if 'browser' in locals() and browser.is_connected():
#             browser.close()

# if __name__ == "__main__":
#     with sync_playwright() as playwright:
#         run(playwright)
# import pandas as pd
# import os
# import traceback
# import time
# from playwright.sync_api import sync_playwright, TimeoutError

# def wait_for_loader_to_disappear(page):
#     """Waits for the loading overlay to disappear."""
#     try:
#         page.wait_for_selector('div.ui-blockui-document', state='hidden', timeout=30000)
#         time.sleep(1)  # small buffer
#     except TimeoutError:
#         print("      - ⚠️ Loader did not disappear in time.")

# def wait_for_table_data(page):
#     """Wait until table has more than 1 row or timeout."""
#     try:
#         page.wait_for_function(
#             """() => {
#                 const table = document.querySelector('div.ui-datatable-scrollable-body tbody');
#                 return table && table.rows.length > 1;
#             }""",
#             timeout=8000
#         )
#     except:
#         pass

# def scrape_and_summarize(page, year=None, month=None):
#     """
#     Auto-detect headers and sum numeric columns from the visible table.
#     """
#     try:
#         body_div_selector = "div.ui-datatable-scrollable-body"
#         head_div_selector = "div.ui-datatable-scrollable-header"
        
#         page.wait_for_selector(body_div_selector, state='visible', timeout=15000)

#         # Get headers dynamically
#         header_cells = page.locator(f"{head_div_selector} thead tr th").all_inner_texts()
#         headers = [h.strip() for h in header_cells if h.strip()]
#         if not headers:
#             print(f"      - ⚠️ Could not read headers for {month} {year}.")
#             return None

#         rows = page.locator(f"{body_div_selector} tbody tr").all()
#         all_rows_data = []

#         for row in rows:
#             cells = row.locator("td").all_inner_texts()
#             cells = [c.strip() for c in cells]

#             if not any(cells):
#                 continue
#             if all(c == '' for c in cells[1:]):
#                 continue

#             if len(cells) < len(headers):
#                 cells += [''] * (len(headers) - len(cells))
#             elif len(cells) > len(headers):
#                 cells = cells[:len(headers)]

#             all_rows_data.append(cells)

#         if not all_rows_data:
#             print(f"      - ⚠️ No valid data rows found for {month} {year}.")
#             return None

#         df = pd.DataFrame(all_rows_data, columns=headers)

#         # Keep only numeric columns except category column
#         numeric_cols = [col for col in df.columns[1:]]

#         for col in numeric_cols:
#             df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce').fillna(0)

#         summary = df[numeric_cols].sum().to_dict()
#         return summary

#     except Exception as e:
#         print(f"      - ❌ Error in scrape_and_summarize for {month} {year}: {e}")
#         return None

# def save_to_csv(data, filename):
#     """Appends data to CSV file incrementally."""
#     df = pd.DataFrame([data])
#     file_exists = os.path.isfile(filename)
#     if file_exists:
#         df.to_csv(filename, mode='a', header=False, index=False)
#     else:
#         df.to_csv(filename, mode='w', header=True, index=False)

# def aggregate_quarters(input_file, output_file):
#     """Aggregate monthly data into quarterly totals."""
#     df = pd.read_csv(input_file)

#     # Ensure numeric columns
#     numeric_cols = [col for col in df.columns if col not in ['YEAR', 'MONTH']]
#     for col in numeric_cols:
#         df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

#     # Define month to quarter mapping
#     q1_months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN"]
#     q2_months = ["JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

#     df['Quarter'] = df['MONTH'].apply(lambda m: "Q1" if m in q1_months else "Q2")

#     # Group and sum
#     agg_df = df.groupby(['YEAR', 'Quarter'])[numeric_cols].sum().reset_index()

#     # Ensure column order
#     final_cols = ['YEAR', 'Quarter', '4WIC', 'LMV', 'MMV', 'HMV', 'TOTAL_4W',
#                   '2WIC', '2WN', '2WT', 'TOTAL_2W', '3WN', '3WT', 'TOTAL_3W']
#     for col in final_cols:
#         if col not in agg_df.columns:
#             agg_df[col] = 0  # Fill missing if not present

#     agg_df = agg_df[final_cols]

#     agg_df.to_csv(output_file, index=False)
#     print(f"✅ Quarterly data saved to {output_file}")

# def run(playwright):
#     YEARS_TO_SCRAPE = [str(year) for year in range(2025, 2001, -1)]
#     MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
#               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

#     OUTPUT_FILENAME = "vahan_monthly_summary.csv"
#     LOADER_SELECTOR = 'div.ui-blockui-document'

#     browser = playwright.chromium.launch(headless=False, slow_mo=50)
#     context = browser.new_context(user_agent="Mozilla/5.0")
#     page = context.new_page()

#     try:
#         print("➡️ Navigating to URL...")
#         page.goto("https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml", timeout=90000)
#         page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=60000)

#         print("\n➡️ Setting up axes...")
#         page.locator("label#xaxisVar_label").click()
#         page.locator("#xaxisVar_panel").wait_for(state='visible', timeout=10000)
#         page.locator("li#xaxisVar_0").click()
#         print("✅ Axes set to Vehicle Class vs Vehicle Category.")

#         for year in YEARS_TO_SCRAPE:
#             print(f"\n▶️ Processing Year: {year}")

#             # Select Year
#             success = False
#             for attempt in range(3):
#                 try:
#                     page.locator("label#selectedYear_label").click()
#                     year_panel = page.locator("#selectedYear_panel")
#                     year_panel.wait_for(state='visible', timeout=10000)
#                     year_panel.locator(f"li[data-label='{year}']").click(timeout=5000)
#                     success = True
#                     print(f"   - ✅ Selected year on attempt {attempt + 1}.")
#                     break
#                 except Exception:
#                     print(f"   - ⚠️ Attempt {attempt + 1} failed. Retrying...")
#                     if page.locator("#selectedYear_panel").is_visible():
#                         page.locator("label#selectedYear_label").click()
#                     time.sleep(2)
#             if not success:
#                 print(f"   - ❌ Skipping {year}.")
#                 continue

#             wait_for_loader_to_disappear(page)

#             for month in MONTHS:
#                 try:
#                     print(f"    - Selecting month: {month}")

#                     month_success = False
#                     for month_attempt in range(3):
#                         try:
#                             page.locator("label#groupingTable\\:selectMonth_label").click()
#                             month_panel = page.locator("#groupingTable\\:selectMonth_panel")
#                             month_panel.wait_for(state='visible', timeout=10000)
#                             month_panel.locator(f"li[data-label='{month}']").click(timeout=5000)
#                             month_success = True
#                             break
#                         except Exception:
#                             print(f"      - ⚠️ Month selection attempt {month_attempt + 1} failed.")
#                             if page.locator("#groupingTable\\:selectMonth_panel").is_visible():
#                                 page.locator("label#groupingTable\\:selectMonth_label").click()
#                             time.sleep(1)

#                     if not month_success:
#                         raise Exception("All month selection attempts failed.")

#                     wait_for_loader_to_disappear(page)
#                     wait_for_table_data(page)

#                     month_summary = scrape_and_summarize(page, year, month)
#                     if month_summary:
#                         month_summary["YEAR"] = year
#                         month_summary["MONTH"] = month
#                         save_to_csv(month_summary, OUTPUT_FILENAME)
#                         print(f"      ✅ {month} {year} processed & saved.")
#                     else:
#                         print(f"      ⚠️ No data for {month} {year}")

#                 except Exception as month_error:
#                     print(f"    - ⚠️ Could not process month {month}. Error: {month_error}")

#         # After scraping → aggregate quarterly
#         aggregate_quarters(OUTPUT_FILENAME, "vahan_quarterly_summary.csv")

#     except Exception as e:
#         print(f"\n\n❌ A SCRIPT-LEVEL ERROR OCCURRED: {e}")
#         traceback.print_exc()
#         page.screenshot(path="fatal_script_error.png")

#     finally:
#         print("\n🎉 Script execution finished.")
#         if 'browser' in locals() and browser.is_connected():
#             browser.close()

# if __name__ == "__main__":
#     with sync_playwright() as playwright:
#         run(playwright)

# import pandas as pd
# import os
# import traceback
# import time
# from playwright.sync_api import sync_playwright, TimeoutError

# def wait_for_loader_to_disappear(page):
#     """Wait for the loading overlay to disappear."""
#     try:
#         page.wait_for_selector('div.ui-blockui-document', state='hidden', timeout=30000)
#         time.sleep(1)  # buffer
#     except TimeoutError:
#         print("      - ⚠️ Loader did not disappear in time.")

# def wait_for_table_data(page):
#     """Wait until table has more than 1 row."""
#     try:
#         page.wait_for_function(
#             """() => {
#                 const table = document.querySelector('div.ui-datatable-scrollable-body tbody');
#                 return table && table.rows.length > 1;
#             }""",
#             timeout=8000
#         )
#     except:
#         pass

# def scrape_and_summarize(page, year=None, month=None):
#     """
#     Auto-detect headers and sum numeric columns from the visible table.
#     """
#     try:
#         body_div_selector = "div.ui-datatable-scrollable-body"
#         head_div_selector = "div.ui-datatable-scrollable-header"
        
#         page.wait_for_selector(body_div_selector, state='visible', timeout=15000)

#         header_cells = page.locator(f"{head_div_selector} thead tr th").all_inner_texts()
#         headers = [h.strip() for h in header_cells if h.strip()]
#         if not headers:
#             print(f"      - ⚠️ Could not read headers for {month} {year}.")
#             return None

#         rows = page.locator(f"{body_div_selector} tbody tr").all()
#         all_rows_data = []

#         for row in rows:
#             cells = row.locator("td").all_inner_texts()
#             cells = [c.strip() for c in cells]

#             if not any(cells):
#                 continue
#             if all(c == '' for c in cells[1:]):
#                 continue

#             if len(cells) < len(headers):
#                 cells += [''] * (len(headers) - len(cells))
#             elif len(cells) > len(headers):
#                 cells = cells[:len(headers)]

#             all_rows_data.append(cells)

#         if not all_rows_data:
#             print(f"      - ⚠️ No valid data rows found for {month} {year}.")
#             return None

#         df = pd.DataFrame(all_rows_data, columns=headers)

#         numeric_cols = [col for col in df.columns[1:]]
#         for col in numeric_cols:
#             df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce').fillna(0)

#         summary = df[numeric_cols].sum().to_dict()
#         return summary

#     except Exception as e:
#         print(f"      - ❌ Error in scrape_and_summarize for {month} {year}: {e}")
#         return None

# def save_to_csv(data, filename):
#     """Appends data to CSV file incrementally."""
#     df = pd.DataFrame([data])
#     file_exists = os.path.isfile(filename)
#     if file_exists:
#         df.to_csv(filename, mode='a', header=False, index=False)
#     else:
#         df.to_csv(filename, mode='w', header=True, index=False)

# def aggregate_quarters(input_file, output_file):
#     """Aggregate monthly data into quarterly totals."""
#     df = pd.read_csv(input_file)

#     numeric_cols = [col for col in df.columns if col not in ['YEAR', 'MONTH']]
#     for col in numeric_cols:
#         df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

#     q1_months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN"]
#     q2_months = ["JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

#     df['Quarter'] = df['MONTH'].apply(lambda m: "Q1" if m in q1_months else "Q2")
#     agg_df = df.groupby(['YEAR', 'Quarter'])[numeric_cols].sum().reset_index()

#     final_cols = ['YEAR', 'Quarter', '4WIC', 'LMV', 'MMV', 'HMV', 'TOTAL_4W',
#                   '2WIC', '2WN', '2WT', 'TOTAL_2W', '3WN', '3WT', 'TOTAL_3W']
#     for col in final_cols:
#         if col not in agg_df.columns:
#             agg_df[col] = 0

#     agg_df = agg_df[final_cols]
#     agg_df.to_csv(output_file, index=False)
#     print(f"✅ Quarterly data saved to {output_file}")

# def run(playwright):
#     YEARS_TO_SCRAPE = [str(year) for year in range(2025, 2001, -1)]
#     MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
#               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

#     OUTPUT_FILENAME = "vahan_monthly_summary.csv"
#     LOADER_SELECTOR = 'div.ui-blockui-document'

#     browser = playwright.chromium.launch(headless=False, slow_mo=50)
#     context = browser.new_context(user_agent="Mozilla/5.0")
#     page = context.new_page()

#     try:
#         print("➡️ Navigating to URL...")
#         page.goto("https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml", timeout=90000)
#         page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=60000)

#         print("\n➡️ Setting up axes...")
#         page.locator("label#xaxisVar_label").click()
#         page.locator("#xaxisVar_panel").wait_for(state='visible', timeout=10000)
#         page.locator("li#xaxisVar_0").click()
#         print("✅ Axes set to Vehicle Class vs Vehicle Category.")

#         for year in YEARS_TO_SCRAPE:
#             print(f"\n▶️ Processing Year: {year}")

#             success = False
#             for attempt in range(3):
#                 try:
#                     page.locator("label#selectedYear_label").click()
#                     year_panel = page.locator("#selectedYear_panel")
#                     year_panel.wait_for(state='visible', timeout=10000)
#                     year_panel.locator(f"li[data-label='{year}']").click(timeout=5000)
#                     success = True
#                     print(f"   - ✅ Selected year on attempt {attempt + 1}.")
#                     break
#                 except Exception:
#                     print(f"   - ⚠️ Attempt {attempt + 1} failed. Retrying...")
#                     if page.locator("#selectedYear_panel").is_visible():
#                         page.locator("label#selectedYear_label").click()
#                     time.sleep(2)
#             if not success:
#                 print(f"   - ❌ Skipping {year}.")
#                 continue

#             wait_for_loader_to_disappear(page)

#             for month in MONTHS:
#                 try:
#                     print(f"    - Selecting month: {month}")

#                     month_success = False
#                     for month_attempt in range(3):
#                         try:
#                             page.locator("label#groupingTable\\:selectMonth_label").click()
#                             month_panel = page.locator("#groupingTable\\:selectMonth_panel")
#                             month_panel.wait_for(state='visible', timeout=10000)
#                             month_panel.locator(f"li[data-label='{month}']").click(timeout=5000)
#                             month_success = True
#                             break
#                         except Exception:
#                             print(f"      - ⚠️ Month selection attempt {month_attempt + 1} failed.")
#                             if page.locator("#groupingTable\\:selectMonth_panel").is_visible():
#                                 page.locator("label#groupingTable\\:selectMonth_label").click()
#                             time.sleep(1)

#                     if not month_success:
#                         raise Exception("All month selection attempts failed.")

#                     wait_for_loader_to_disappear(page)
#                     wait_for_table_data(page)

#                     month_summary = scrape_and_summarize(page, year, month)
#                     if month_summary:
#                         month_summary["YEAR"] = year
#                         month_summary["MONTH"] = month
#                         save_to_csv(month_summary, OUTPUT_FILENAME)
#                         print(f"      ✅ {month} {year} processed & saved.")
#                     else:
#                         print(f"      ⚠️ No data for {month} {year}")

#                 except Exception as month_error:
#                     print(f"    - ⚠️ Could not process month {month}. Error: {month_error}")

#         aggregate_quarters(OUTPUT_FILENAME, "vahan_quarterly_summary.csv")

#     except Exception as e:
#         print(f"\n\n❌ A SCRIPT-LEVEL ERROR OCCURRED: {e}")
#         traceback.print_exc()
#         page.screenshot(path="fatal_script_error.png")

#     finally:
#         print("\n🎉 Script execution finished.")
#         if 'browser' in locals() and browser.is_connected():
#             browser.close()

# if __name__ == "__main__":
#     with sync_playwright() as playwright:
#         run(playwright)

import pandas as pd
import os
import traceback
import time
from playwright.sync_api import sync_playwright, TimeoutError
from datetime import datetime
# ---------------- HELPER FUNCTIONS ----------------

def wait_for_loader_to_disappear(page):
    """Wait for the loading overlay to disappear."""
    try:
        page.wait_for_selector('div.ui-blockui-document', state='hidden', timeout=30000)
        time.sleep(1)  # buffer
    except TimeoutError:
        print("      - ⚠️ Loader did not disappear in time.")

def wait_for_table_data(page):
    """Wait until table has more than 1 row."""
    try:
        page.wait_for_function(
            """() => {
                const table = document.querySelector('div.ui-datatable-scrollable-body tbody');
                return table && table.rows.length > 1;
            }""",
            timeout=8000
        )
    except:
        pass

def scrape_and_summarize(page, year=None, month=None):
    """Auto-detect headers and sum numeric columns from the visible table."""
    try:
        body_div_selector = "div.ui-datatable-scrollable-body"
        head_div_selector = "div.ui-datatable-scrollable-header"
        
        page.wait_for_selector(body_div_selector, state='visible', timeout=15000)

        header_cells = page.locator(f"{head_div_selector} thead tr th").all_inner_texts()
        headers = [h.strip() for h in header_cells if h.strip()]
        if not headers:
            print(f"      - ⚠️ Could not read headers for {month} {year}.")
            return None

        rows = page.locator(f"{body_div_selector} tbody tr").all()
        all_rows_data = []

        for row in rows:
            cells = row.locator("td").all_inner_texts()
            cells = [c.strip() for c in cells]

            if not any(cells):
                continue
            if all(c == '' for c in cells[1:]):
                continue

            if len(cells) < len(headers):
                cells += [''] * (len(headers) - len(cells))
            elif len(cells) > len(headers):
                cells = cells[:len(headers)]

            all_rows_data.append(cells)

        if not all_rows_data:
            print(f"      - ⚠️ No valid data rows found for {month} {year}.")
            return None

        df = pd.DataFrame(all_rows_data, columns=headers)

        numeric_cols = [col for col in df.columns[1:]]
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce').fillna(0)

        summary = df[numeric_cols].sum().to_dict()
        return summary

    except Exception as e:
        print(f"      - ❌ Error in scrape_and_summarize for {month} {year}: {e}")
        return None

def save_to_csv(data, filename):
    """Appends data to CSV file incrementally with headers."""
    # Define column order (sorted by keys for consistency)
    columns = list(data.keys())

    file_exists = os.path.isfile(filename)

    df = pd.DataFrame([data], columns=columns)

    df.to_csv(filename, mode='a', header=not file_exists, index=False)


def aggregate_quarters(input_file, output_file):
    """Aggregate monthly data into quarterly totals."""
    df = pd.read_csv(input_file)

    numeric_cols = [col for col in df.columns if col not in ['YEAR', 'MONTH']]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    q1_months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN"]
    q2_months = ["JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

    df['Quarter'] = df['MONTH'].apply(lambda m: "Q1" if m in q1_months else "Q2")
    agg_df = df.groupby(['YEAR', 'Quarter'])[numeric_cols].sum().reset_index()

    final_cols = ['YEAR', 'Quarter', '4WIC', 'LMV', 'MMV', 'HMV', 'TOTAL_4W',
                  '2WIC', '2WN', '2WT', 'TOTAL_2W', '3WN', '3WT', 'TOTAL_3W']
    for col in final_cols:
        if col not in agg_df.columns:
            agg_df[col] = 0

    agg_df = agg_df[final_cols]
    agg_df.to_csv(output_file, index=False)
    print(f"✅ Quarterly data saved to {output_file}")

# ---------------- MAIN SCRAPER ----------------

def run(playwright):
    YEARS_TO_SCRAPE = [str(year) for year in range(2025, 2024, -1)]
    MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
              "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

    OUTPUT_FILENAME = "vahan_monthly_summary2.csv"
    LOADER_SELECTOR = 'div.ui-blockui-document'

    browser = playwright.chromium.launch(headless=False, slow_mo=50)
    context = browser.new_context(user_agent="Mozilla/5.0")
    page = context.new_page()

    try:
        print("➡️ Navigating to URL...")
        page.goto("https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml", timeout=90000)
        page.wait_for_selector(LOADER_SELECTOR, state='hidden', timeout=60000)

        print("\n➡️ Setting up axes...")
        page.locator("label#xaxisVar_label").click()
        page.locator("#xaxisVar_panel").wait_for(state='visible', timeout=10000)
        page.locator("li#xaxisVar_0").click()
        print("✅ Axes set to Vehicle Class vs Vehicle Category.")

        for year in YEARS_TO_SCRAPE:
            print(f"\n▶️ Processing Year: {year}")

            success = False
            for attempt in range(3):
                try:
                    page.locator("label#selectedYear_label").click()
                    year_panel = page.locator("#selectedYear_panel")
                    year_panel.wait_for(state='visible', timeout=10000)
                    year_panel.locator(f"li[data-label='{year}']").scroll_into_view_if_needed()
                    year_panel.locator(f"li[data-label='{year}']").click(timeout=5000)
                    success = True
                    print(f"   - ✅ Selected year on attempt {attempt + 1}.")
                    break
                except Exception:
                    print(f"   - ⚠️ Attempt {attempt + 1} failed. Retrying...")
                    if page.locator("#selectedYear_panel").is_visible():
                        page.locator("label#selectedYear_label").click()
                    time.sleep(2)
            if not success:
                print(f"   - ❌ Skipping {year}.")
                continue

            wait_for_loader_to_disappear(page)

            for month in MONTHS:
                try:
                    print(f"    - Selecting month: {month}")

                    month_success = False
                    for month_attempt in range(3):
                        try:
                            page.locator("label#groupingTable\\:selectMonth_label").click()
                            month_panel = page.locator("#groupingTable\\:selectMonth_panel")
                            month_panel.wait_for(state='visible', timeout=10000)

                            # SCROLL to month to avoid invisible elements (SEP–DEC fix)
                            month_item = month_panel.locator(f"li[data-label='{month}']")
                            month_item.scroll_into_view_if_needed()
                            time.sleep(0.3)
                            month_item.click(timeout=5000)

                            month_success = True
                            break
                        except Exception:
                            print(f"      - ⚠️ Month selection attempt {month_attempt + 1} failed.")
                            if page.locator("#groupingTable\\:selectMonth_panel").is_visible():
                                page.locator("label#groupingTable\\:selectMonth_label").click()
                            time.sleep(1)

                    if not month_success:
                        raise Exception("All month selection attempts failed.")

                    wait_for_loader_to_disappear(page)
                    wait_for_table_data(page)

                    month_summary = scrape_and_summarize(page, year, month)
                    if month_summary:
                        month_summary["YEAR"] = year
                        month_summary["MONTH"] = month
                        save_to_csv(month_summary, OUTPUT_FILENAME)
                        print(f"      ✅ {month} {year} processed & saved.")
                    else:
                        print(f"      ⚠️ No data for {month} {year}")

                except Exception as month_error:
                    print(f"    - ⚠️ Could not process month {month}. Error: {month_error}")

        aggregate_quarters(OUTPUT_FILENAME, "vahan_quarterly_summary.csv")

    except Exception as e:
        print(f"\n\n❌ A SCRIPT-LEVEL ERROR OCCURRED: {e}")
        traceback.print_exc()
        page.screenshot(path="fatal_script_error.png")

    finally:
        print("\n🎉 Script execution finished.")
        if 'browser' in locals() and browser.is_connected():
            browser.close()

if __name__ == "__main__":
    with sync_playwright() as playwright:
        run(playwright)
