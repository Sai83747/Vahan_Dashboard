# import asyncio
# import csv
# import hashlib
# from playwright.async_api import async_playwright

# BASE_URL = "https://vahan.parivahan.gov.in/vahan4dashboard/"
# YEARS = list(range(2024, 2001, -1))  # From 2024 down to 2002


# async def select_primefaces_option(page, trigger_selector, option_label):
#     await page.click(trigger_selector)
#     await page.wait_for_selector(f"li[data-label='{option_label}']", timeout=10000)
#     await page.click(f"li[data-label='{option_label}']")


# async def get_table_data(page):
#     rows = await page.query_selector_all("table tbody tr")
#     data = []
#     for row in rows:
#         cols = await row.query_selector_all("td")
#         row_data = []
#         for idx, col in enumerate(cols):
#             text = (await col.inner_text()).strip()
#             if idx == 0:  # Maker column → hash it
#                 text = hashlib.sha256(text.encode("utf-8")).hexdigest()
#             row_data.append(text)
#         data.append(row_data)
#     return data


# async def wait_for_table_update(page, old_count, old_first, timeout=30000):
#     return await page.wait_for_function(
#         """
#         ([oldCount, oldFirst]) => {
#             const rows = document.querySelectorAll('table tbody tr');
#             if (rows.length === 0) return false;
#             const firstRow = rows[0].innerText.trim();
#             return rows.length !== oldCount || firstRow !== oldFirst;
#         }
#         """,
#         arg=[old_count, old_first],
#         timeout=timeout,
#     )


# async def go_through_pagination(page):
#     all_data = []
#     while True:
#         # Scrape current page
#         table_data = await get_table_data(page)
#         all_data.extend(table_data)

#         # Find the Next button dynamically each time
#         next_btn = page.locator("a.ui-paginator-next:not(.ui-state-disabled)")

#         if await next_btn.count() == 0:
#             break  # No next page

#         # Get old state for change detection
#         old_count = len(table_data)
#         old_first = table_data[0][0] if table_data else ""

#         # Click next and wait for update
#         await next_btn.click()
#         await page.wait_for_selector("#j_idt130_blocker", state="hidden", timeout=30000)  # Wait overlay to disappear
#         await wait_for_table_update(page, old_count, old_first, timeout=30000)

#     return all_data


# # async def scrape():
# #     async with async_playwright() as p:
# #         browser = await p.chromium.launch(headless=False)
# #         page = await browser.new_page()
# #         await page.goto(BASE_URL)
# #         await page.wait_for_selector("#xaxisVar .ui-selectonemenu-trigger")

# #         all_years_data = []

# #         for year in YEARS:
# #             print(f"Scraping year {year}...")

# #             await select_primefaces_option(page, "#xaxisVar .ui-selectonemenu-trigger", "Month Wise")
# #             await select_primefaces_option(page, "#yaxisVar .ui-selectonemenu-trigger", "Maker")
# #             await select_primefaces_option(page, "#selectedYear .ui-selectonemenu-trigger", str(year))

# #             # Capture table state before refresh
# #             rows = await page.query_selector_all("table tbody tr")
# #             old_count = len(rows)
# #             old_first = await rows[0].inner_text() if rows else ""

# #             await page.click("#j_idt71")  # Refresh
# #             await wait_for_table_update(page, old_count, old_first, timeout=30000)

# #             # Scrape all pagination pages
# #             data = await go_through_pagination(page)

# #             for row in data:
# #                 row.insert(0, year)
# #             all_years_data.extend(data)

# #         # Save to CSV
# #         with open("maker_month_data.csv", "w", newline="", encoding="utf-8") as f:
# #             writer = csv.writer(f)
# #             writer.writerow(
# #                 ["Year", "Maker (hashed)", "Month", "Value1", "Value2", "Value3", "Value4", "Value5", "Value6"]
# #             )
# #             writer.writerows(all_years_data)

# #         await browser.close()

# async def scrape():
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=False)
#         page = await browser.new_page()
#         await page.goto(BASE_URL)
#         await page.wait_for_selector("#xaxisVar .ui-selectonemenu-trigger")

#         # Initialize CSV file with header
#         with open("maker_month_data.csv", "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(
#                 ["Year", "Maker (hashed)", "Month", "Value1", "Value2", "Value3", "Value4", "Value5", "Value6"]
#             )

#         for year in YEARS:
#             print(f"Scraping year {year}...")

#             # Select X-axis = Month Wise
#             await select_primefaces_option(page, "#xaxisVar .ui-selectonemenu-trigger", "Month Wise")

#             # Select Y-axis = Maker
#             await select_primefaces_option(page, "#yaxisVar .ui-selectonemenu-trigger", "Maker")

#             # Select Year
#             await select_primefaces_option(page, "#selectedYear .ui-selectonemenu-trigger", str(year))

#             # Capture old table state before refresh
#             rows = await page.query_selector_all("table tbody tr")
#             old_count = len(rows)
#             old_first = await rows[0].inner_text() if rows else ""

#             # Click refresh
#             await page.click("#j_idt71")
#             await wait_for_table_update(page, old_count, old_first, timeout=30000)

#             # Scrape all pages for this year
#             data = await go_through_pagination(page)

#             # Add year column
#             for row in data:
#                 row.insert(0, year)

#             # Save immediately to CSV (append mode)
#             with open("maker_month_data.csv", "a", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerows(data)

#             print(f"✔ Year {year} saved ({len(data)} rows)")

#         await browser.close()

# if __name__ == "__main__":
#     asyncio.run(scrape())
# import asyncio
# import csv
# import hashlib
# import re
# from playwright.async_api import async_playwright

# BASE_URL = "https://vahan.parivahan.gov.in/vahan4dashboard/"
# YEARS = list(range(2020, 2001, -1))  # From 2024 down to 2002


# def normalize_maker(name: str) -> str:
#     """Normalize maker name for consistent hashing."""
#     # Remove leading/trailing spaces, collapse multiple spaces, and uppercase
#     name = re.sub(r"\s+", " ", name.strip())
#     return name.upper()


# async def select_primefaces_option(page, trigger_selector, option_label):
#     await page.click(trigger_selector)
#     await page.wait_for_selector(f"li[data-label='{option_label}']", timeout=10000)
#     await page.click(f"li[data-label='{option_label}']")


# async def get_table_data(page):
#     rows = await page.query_selector_all("table tbody tr")
#     data = []
#     for row in rows:
#         cols = await row.query_selector_all("td")
#         if not cols:
#             continue

#         row_values = [(await col.inner_text()).strip() for col in cols]
#         maker_name = normalize_maker(row_values[0])

#         # Check if all numeric columns are empty/zero → skip
#         numeric_vals = [
#             int(val.replace(",", "")) if val.replace(",", "").isdigit() else 0
#             for val in row_values[1:]
#         ]
#         if sum(numeric_vals) == 0:
#             continue

#         maker_hash = hashlib.sha256(maker_name.encode("utf-8")).hexdigest()
#         row_values[0] = maker_hash
#         data.append(row_values)

#     return data


# async def wait_for_table_update(page, old_count, old_first, timeout=30000):
#     return await page.wait_for_function(
#         """
#         ([oldCount, oldFirst]) => {
#             const rows = document.querySelectorAll('table tbody tr');
#             if (rows.length === 0) return false;
#             const firstRow = rows[0].innerText.trim();
#             return rows.length !== oldCount || firstRow !== oldFirst;
#         }
#         """,
#         arg=[old_count, old_first],
#         timeout=timeout,
#     )


# async def go_through_pagination(page):
#     all_data = []
#     while True:
#         table_data = await get_table_data(page)
#         all_data.extend(table_data)

#         next_btn = page.locator("a.ui-paginator-next:not(.ui-state-disabled)")
#         if await next_btn.count() == 0:
#             break

#         old_count = len(table_data)
#         old_first = table_data[0][0] if table_data else ""

#         await next_btn.click()
#         try:
#             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#         except:
#             pass
#         await wait_for_table_update(page, old_count, old_first, timeout=30000)

#     return all_data


# async def scrape():
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=False)
#         page = await browser.new_page()
#         await page.goto(BASE_URL)
#         await page.wait_for_selector("#xaxisVar .ui-selectonemenu-trigger")

#         # CSV header
#         with open("maker_month_data.csv", "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(
#                 ["Year", "Maker (hashed)", "Month", "Value1", "Value2", "Value3", "Value4", "Value5", "Value6"]
#             )

#         for year in YEARS:
#             print(f"📅 Scraping year {year}...")

#             await select_primefaces_option(page, "#xaxisVar .ui-selectonemenu-trigger", "Month Wise")
#             await select_primefaces_option(page, "#yaxisVar .ui-selectonemenu-trigger", "Maker")
#             await select_primefaces_option(page, "#selectedYear .ui-selectonemenu-trigger", str(year))

#             rows = await page.query_selector_all("table tbody tr")
#             old_count = len(rows)
#             old_first = await rows[0].inner_text() if rows else ""

#             await page.click("#j_idt71")
#             try:
#                 await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#             except:
#                 pass
#             await wait_for_table_update(page, old_count, old_first, timeout=30000)

#             data = await go_through_pagination(page)

#             for row in data:
#                 row.insert(0, year)

#             with open("maker_month_data.csv", "a", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerows(data)

#             print(f"✔ Year {year} saved ({len(data)} rows)")

#         await browser.close()


# if __name__ == "__main__":
#     asyncio.run(scrape())
# import asyncio
# import csv
# import hashlib
# import re
# from playwright.async_api import async_playwright

# BASE_URL = "https://vahan.parivahan.gov.in/vahan4dashboard/"
# YEARS = list(range(2025, 2001, -1))  # 2020 down to 2002


# def normalize_maker(name: str) -> str:
#     """Normalize maker name for consistent hashing."""
#     name = re.sub(r"\s+", " ", name.strip())
#     return name.upper()


# async def select_primefaces_option(page, trigger_selector, option_label):
#     await page.click(trigger_selector)
#     await page.wait_for_selector(f"li[data-label='{option_label}']", timeout=10000)
#     await page.click(f"li[data-label='{option_label}']")


# async def get_table_data(page):
#     rows = await page.query_selector_all("table tbody tr")
#     data = []
#     for row in rows:
#         cols = await row.query_selector_all("td")
#         if not cols:
#             continue

#         row_values = [(await col.inner_text()).strip() for col in cols]
#         maker_name = normalize_maker(row_values[0])

#         numeric_vals = [
#             int(val.replace(",", "")) if val.replace(",", "").isdigit() else 0
#             for val in row_values[1:]
#         ]
#         if sum(numeric_vals) == 0:
#             continue

#         maker_hash = hashlib.sha256(maker_name.encode("utf-8")).hexdigest()
#         row_values[0] = maker_hash
#         data.append(row_values)

#     return data


# async def wait_for_table_update(page, old_count, old_first, timeout=30000):
#     return await page.wait_for_function(
#         """
#         ([oldCount, oldFirst]) => {
#             const rows = document.querySelectorAll('table tbody tr');
#             if (rows.length === 0) return false;
#             const firstRow = rows[0].innerText.trim();
#             return rows.length !== oldCount || firstRow !== oldFirst;
#         }
#         """,
#         arg=[old_count, old_first],
#         timeout=timeout,
#     )


# async def reset_to_first_page(page):
#     """Ensure we are on the first pagination page before scraping."""
#     first_btn = page.locator("a.ui-paginator-first:not(.ui-state-disabled)")
#     if await first_btn.count() > 0:
#         await first_btn.click()
#         try:
#             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=10000)
#         except:
#             pass


# async def go_through_pagination(page):
#     all_data = []
#     while True:
#         table_data = await get_table_data(page)
#         all_data.extend(table_data)

#         next_btn = page.locator("a.ui-paginator-next:not(.ui-state-disabled)")
#         if await next_btn.count() == 0:
#             break

#         old_count = len(table_data)
#         old_first = table_data[0][0] if table_data else ""

#         await next_btn.click()
#         try:
#             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#         except:
#             pass
#         await wait_for_table_update(page, old_count, old_first, timeout=30000)

#     return all_data


# async def scrape():
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=False)
#         page = await browser.new_page()
#         await page.goto(BASE_URL)
#         await page.wait_for_selector("#xaxisVar .ui-selectonemenu-trigger")

#         # CSV header
#         with open("maker_month_data.csv", "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(
#                 ["Year", "Maker (hashed)", "Month", "Value1", "Value2", "Value3", "Value4", "Value5", "Value6"]
#             )

#         for year in YEARS:
#             print(f"📅 Scraping year {year}...")

#             # Select dropdowns
#             await select_primefaces_option(page, "#xaxisVar .ui-selectonemenu-trigger", "Month Wise")
#             await select_primefaces_option(page, "#yaxisVar .ui-selectonemenu-trigger", "Maker")
#             await select_primefaces_option(page, "#selectedYear .ui-selectonemenu-trigger", str(year))

#             # Wait for refresh
#             rows = await page.query_selector_all("table tbody tr")
#             old_count = len(rows)
#             old_first = await rows[0].inner_text() if rows else ""
#             await page.click("#j_idt71")  # submit button
#             try:
#                 await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#             except:
#                 pass
#             await wait_for_table_update(page, old_count, old_first, timeout=30000)

#             # Reset pagination before scraping
#             await reset_to_first_page(page)

#             # Scrape all pages
#             data = await go_through_pagination(page)

#             # Add year column
#             for row in data:
#                 row.insert(0, year)

#             # Append to CSV
#             with open("maker_month_data.csv", "a", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerows(data)

#             print(f"✔ Year {year} saved ({len(data)} rows)")

#         await browser.close()


# if __name__ == "__main__":
# #     asyncio.run(scrape())
# import asyncio
# import csv
# import hashlib
# import re
# from playwright.async_api import async_playwright

# BASE_URL = "https://vahan.parivahan.gov.in/vahan4dashboard/vahan/vahan/view/reportview.xhtml"
# YEARS = list(range(2015, 2001, -1))  # 2020 down to 2002


# def normalize_maker(name: str) -> str:
#     """Normalize maker name for consistent hashing."""
#     name = re.sub(r"\s+", " ", name.strip())
#     return name.upper()


# async def select_primefaces_option(page, trigger_selector, option_label):
#     """Select an option from a PrimeFaces dropdown."""
#     await page.click(trigger_selector)
#     await page.wait_for_selector(f"li[data-label='{option_label}']", timeout=10000)
#     await page.click(f"li[data-label='{option_label}']")


# async def get_table_data(page):
#     """Extract and hash table data."""
#     rows = await page.query_selector_all("table tbody tr")
#     data = []
#     for row in rows:
#         cols = await row.query_selector_all("td")
#         if not cols:
#             continue

#         row_values = [(await col.inner_text()).strip() for col in cols]
#         maker_name = normalize_maker(row_values[0])

#         numeric_vals = [
#             int(val.replace(",", "")) if val.replace(",", "").isdigit() else 0
#             for val in row_values[1:]
#         ]
#         if sum(numeric_vals) == 0:
#             continue

#         maker_hash = hashlib.sha256(maker_name.encode("utf-8")).hexdigest()
#         row_values[0] = maker_hash
#         data.append(row_values)

#     return data


# async def wait_for_table_update(page, old_count, old_first, timeout=30000):
#     """Wait until table data changes."""
#     return await page.wait_for_function(
#         """
#         ([oldCount, oldFirst]) => {
#             const rows = document.querySelectorAll('table tbody tr');
#             if (rows.length === 0) return false;
#             const firstRow = rows[0].innerText.trim();
#             return rows.length !== oldCount || firstRow !== oldFirst;
#         }
#         """,
#         arg=[old_count, old_first],
#         timeout=timeout,
#     )


# async def reset_to_first_page(page):
#     """Reset pagination to the first page."""
#     first_btn = page.locator("a.ui-paginator-first:not(.ui-state-disabled)")
#     if await first_btn.count() > 0:
#         await first_btn.click()
#         try:
#             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=10000)
#         except:
#             pass


# # async def go_through_pagination(page):
# #     """Scrape all pages for the current selection."""
# #     all_data = []
# #     while True:
# #         table_data = await get_table_data(page)
# #         all_data.extend(table_data)

# #         next_btn = page.locator("a.ui-paginator-next:not(.ui-state-disabled)")
# #         if await next_btn.count() == 0:
# #             break

# #         old_count = len(table_data)
# #         old_first = table_data[0][0] if table_data else ""

# #         await next_btn.click()
# #         try:
# #             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
# #         except:
# #             pass
# #         await wait_for_table_update(page, old_count, old_first, timeout=30000)

# #     return all_data
# async def go_through_pagination(page):
#     all_data = []

#     while True:
#         # Always scrape current page first
#         table_data = await get_table_data(page)
#         all_data.extend(table_data)

#         # Check if "Next" button exists and is clickable
#         next_btn = page.locator("a.ui-paginator-next:not(.ui-state-disabled)")
#         if await next_btn.count() == 0:
#             # No more pages → stop
#             break

#         # Store old state before clicking
#         old_count = len(table_data)
#         old_first = table_data[0][0] if table_data else ""

#         await next_btn.click()
#         try:
#             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#         except:
#             pass
#         await wait_for_table_update(page, old_count, old_first, timeout=30000)

#     return all_data


# async def scrape():
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=False)
#         page = await browser.new_page()
#         await page.goto(BASE_URL)
#         await page.wait_for_selector("#xaxisVar .ui-selectonemenu-trigger")

#         with open("maker_month_data.csv", "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(
#                 ["Year", "Maker (hashed)", "Month", "Value1", "Value2", "Value3", "Value4", "Value5", "Value6"]
#             )

#         for year in YEARS:
#             print(f"📅 Scraping year {year}...")

#             await select_primefaces_option(page, "#xaxisVar .ui-selectonemenu-trigger", "Month Wise")
#             await select_primefaces_option(page, "#yaxisVar .ui-selectonemenu-trigger", "Maker")
#             await select_primefaces_option(page, "#selectedYear .ui-selectonemenu-trigger", str(year))

#             rows = await page.query_selector_all("table tbody tr")
#             old_count = len(rows)
#             old_first = await rows[0].inner_text() if rows else ""

#             await page.click("#j_idt71")
#             try:
#                 await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#             except:
#                 pass
#             await wait_for_table_update(page, old_count, old_first, timeout=30000)

#             # ✅ Reset pagination to first page after selecting year
#             await reset_to_first_page(page)

#             data = await go_through_pagination(page)

#             for row in data:
#                 row.insert(0, year)

#             with open("maker_month_data.csv", "a", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerows(data)

#             print(f"✔ Year {year} saved ({len(data)} rows)")

#         await browser.close()


# if __name__ == "__main__":
#     asyncio.run(scrape())
# import asyncio
# import csv
# import hashlib
# import re
# import unicodedata
# from playwright.async_api import async_playwright

# BASE_URL = "https://vahan.parivahan.gov.in/vahan4dashboard/vahan/vahan/view/reportview.xhtml"
# YEARS = list(range(2016, 2001, -1))  # 2015 down to 2002


# def normalize_maker(name: str) -> str:
#     """Normalize maker name for consistent hashing across years."""
#     # Normalize Unicode (removes hidden variations, e.g. non-breaking spaces)
#     name = unicodedata.normalize("NFKD", name)
#     # Collapse multiple spaces into one, strip leading/trailing
#     name = re.sub(r"\s+", " ", name.strip())
#     # Uppercase for stability
#     return name.upper()


# async def select_primefaces_option(page, trigger_selector, option_label):
#     """Select an option from a PrimeFaces dropdown."""
#     await page.click(trigger_selector)
#     await page.wait_for_selector(f"li[data-label='{option_label}']", timeout=10000)
#     await page.click(f"li[data-label='{option_label}']")


# async def get_table_data(page):
#     """Extract and hash table data."""
#     rows = await page.query_selector_all("table tbody tr")
#     data = []

#     for row in rows:
#         cols = await row.query_selector_all("td")
#         if not cols:
#             continue

#         row_values = [(await col.inner_text()).strip() for col in cols]
#         maker_name = normalize_maker(row_values[0])

#         # Convert numeric values safely
#         numeric_vals = [
#             int(val.replace(",", "")) if val.replace(",", "").isdigit() else 0
#             for val in row_values[1:]
#         ]
#         if sum(numeric_vals) == 0:
#             continue  # skip rows with all zeroes

#         # Stable hash → same maker always has same hash
#         maker_hash = hashlib.sha256(maker_name.encode("utf-8")).hexdigest()

#         # Replace first col with cleaned maker name, add hash next to it
#         row_values[0] = maker_name
#         row_values.insert(1, maker_hash)

#         data.append(row_values)

#     return data


# async def wait_for_table_update(page, old_count, old_first, timeout=30000):
#     """Wait until table data changes."""
#     return await page.wait_for_function(
#         """
#         ([oldCount, oldFirst]) => {
#             const rows = document.querySelectorAll('table tbody tr');
#             if (rows.length === 0) return false;
#             const firstRow = rows[0].innerText.trim();
#             return rows.length !== oldCount || firstRow !== oldFirst;
#         }
#         """,
#         arg=[old_count, old_first],
#         timeout=timeout,
#     )


# async def reset_to_first_page(page):
#     """Reset pagination to the first page."""
#     first_btn = page.locator("a.ui-paginator-first:not(.ui-state-disabled)")
#     if await first_btn.count() > 0:
#         await first_btn.click()
#         try:
#             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=10000)
#         except:
#             pass


# async def go_through_pagination(page):
#     """Scrape all pages for the current selection."""
#     all_data = []

#     while True:
#         # Scrape current page
#         table_data = await get_table_data(page)
#         all_data.extend(table_data)

#         # Check if "Next" button exists
#         next_btn = page.locator("a.ui-paginator-next:not(.ui-state-disabled)")
#         if await next_btn.count() == 0:
#             break  # no more pages

#         # Save old state
#         old_count = len(table_data)
#         old_first = table_data[0][0] if table_data else ""

#         await next_btn.click()
#         try:
#             await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#         except:
#             pass
#         await wait_for_table_update(page, old_count, old_first, timeout=30000)

#     return all_data


# async def scrape():
#     async with async_playwright() as p:
#         browser = await p.chromium.launch(headless=False)
#         page = await browser.new_page()
#         await page.goto(BASE_URL)
#         await page.wait_for_selector("#xaxisVar .ui-selectonemenu-trigger")

#         # Write CSV header
#         with open("maker_month_data.csv", "w", newline="", encoding="utf-8") as f:
#             writer = csv.writer(f)
#             writer.writerow(
#                 ["Year", "Maker", "Maker_Hash", "Month",
#                  "Value1", "Value2", "Value3", "Value4", "Value5", "Value6"]
#             )

#         for year in YEARS:
#             print(f"📅 Scraping year {year}...")

#             await select_primefaces_option(page, "#xaxisVar .ui-selectonemenu-trigger", "Month Wise")
#             await select_primefaces_option(page, "#yaxisVar .ui-selectonemenu-trigger", "Maker")
#             await select_primefaces_option(page, "#selectedYear .ui-selectonemenu-trigger", str(year))

#             rows = await page.query_selector_all("table tbody tr")
#             old_count = len(rows)
#             old_first = await rows[0].inner_text() if rows else ""

#             # ✅ Click the "Show" button using role & name instead of fragile ID
#             await page.get_by_role("button", name="Refresh").click()

#             try:
#                 await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
#             except:
#                 pass
#             await wait_for_table_update(page, old_count, old_first, timeout=30000)

#             # Reset pagination
#             await reset_to_first_page(page)

#             # Scrape paginated data
#             data = await go_through_pagination(page)

#             for row in data:
#                 row.insert(0, year)  # add Year as first col

#             # Append to CSV
#             with open("maker_month_data.csv", "a", newline="", encoding="utf-8") as f:
#                 writer = csv.writer(f)
#                 writer.writerows(data)

#             print(f"✔ Year {year} saved ({len(data)} rows)")

#         await browser.close()


# if __name__ == "__main__":
#     asyncio.run(scrape())
import asyncio
import csv
import re
import unicodedata
import os
import time
from playwright.async_api import async_playwright

BASE_URL = "https://vahan.parivahan.gov.in/vahan4dashboard/vahan/vahan/view/reportview.xhtml"
YEARS = list(range(2011, 2009, -1))  # 2025 down to 2002
MAX_RETRIES = 3


def normalize_maker(name: str) -> str:
    name = unicodedata.normalize("NFKD", name)
    name = re.sub(r"\s+", " ", name.strip())
    return name.upper()


async def select_primefaces_option(page, trigger_selector, option_label):
    await page.click(trigger_selector)
    await page.wait_for_selector(f"li[data-label='{option_label}']", timeout=10000)
    await page.click(f"li[data-label='{option_label}']")


async def get_table_data(page):
    rows = await page.query_selector_all("table tbody tr")
    data = []

    for row in rows:
        cols = await row.query_selector_all("td")
        if not cols:
            continue

        try:
            row_values = [(await col.inner_text()).strip() for col in cols]
        except Exception as e:
            print("⚠ Retrying row extraction due to:", str(e))
            await page.wait_for_selector("table tbody tr", timeout=10000)
            cols = await row.query_selector_all("td")
            row_values = [(await col.inner_text()).strip() for col in cols]

        maker_name = normalize_maker(row_values[0])
        numeric_vals = [
            int(val.replace(",", "")) if val.replace(",", "").isdigit() else 0
            for val in row_values[1:]
        ]
        if sum(numeric_vals) == 0:
            continue

        row_values[0] = maker_name
        data.append(row_values)

    return data


async def wait_for_table_update(page, old_count, old_first, timeout=30000):
    return await page.wait_for_function(
        """
        ([oldCount, oldFirst]) => {
            const rows = document.querySelectorAll('table tbody tr');
            if (rows.length === 0) return false;
            const firstRow = rows[0].innerText.trim();
            return rows.length !== oldCount || firstRow !== oldFirst;
        }
        """,
        arg=[old_count, old_first],
        timeout=timeout,
    )


async def reset_to_first_page(page):
    first_btn = page.locator("a.ui-paginator-first:not(.ui-state-disabled)")
    if await first_btn.count() > 0:
        await first_btn.click()
        try:
            await page.wait_for_selector(".ui-blockui", state="hidden", timeout=10000)
        except:
            pass


async def go_through_pagination(page):
    all_data = []
    while True:
        table_data = await get_table_data(page)
        all_data.extend(table_data)

        next_btn = page.locator("a.ui-paginator-next:not(.ui-state-disabled)")
        if await next_btn.count() == 0:
            break

        old_count = len(table_data)
        old_first = table_data[0][0] if table_data else ""

        await next_btn.click()
        try:
            await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
        except:
            pass
        await wait_for_table_update(page, old_count, old_first, timeout=30000)

    return all_data


async def scrape():
    already_done = set()
    if os.path.exists("maker_month_data.csv"):
        with open("maker_month_data.csv", newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)
            already_done = {int(row[0]) for row in reader}

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto(BASE_URL)
        await page.wait_for_selector("#xaxisVar .ui-selectonemenu-trigger")

        if not os.path.exists("maker_month_data.csv"):
            with open("maker_month_data.csv", "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(
                    ["Year", "Maker",
                     "JAN","FEB","MAR","APR","MAY","JUN",
                     "JUL","AUG","SEP","OCT","NOV","DEC","TOTAL"]
                )

        for year in YEARS:
            if year in already_done:
                print(f"⏩ Skipping {year}, already scraped")
                continue

            for attempt in range(1, MAX_RETRIES + 1):
                print(f"📅 Scraping year {year}... (Attempt {attempt}/{MAX_RETRIES})")
                try:
                    await select_primefaces_option(page, "#xaxisVar .ui-selectonemenu-trigger", "Month Wise")
                    await select_primefaces_option(page, "#yaxisVar .ui-selectonemenu-trigger", "Maker")
                    await select_primefaces_option(page, "#selectedYear .ui-selectonemenu-trigger", str(year))

                    rows = await page.query_selector_all("table tbody tr")
                    old_count = len(rows)
                    old_first = await rows[0].inner_text() if rows else ""

                    await page.get_by_role("button", name="Refresh").click()
                    try:
                        await page.wait_for_selector(".ui-blockui", state="hidden", timeout=30000)
                    except:
                        pass
                    await wait_for_table_update(page, old_count, old_first, timeout=30000)

                    await reset_to_first_page(page)
                    data = await go_through_pagination(page)

                    for row in data:
                        row.insert(0, year)

                    with open("maker_month_data.csv", "a", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        writer.writerows(data)

                    print(f"✔ Year {year} saved ({len(data)} rows)")
                    break  # success → stop retrying this year

                except Exception as e:
                    print(f"❌ Error scraping {year} on attempt {attempt}: {e}")
                    if attempt < MAX_RETRIES:
                        print("🔄 Retrying in 5 seconds...")
                        await asyncio.sleep(5)
                    else:
                        print(f"⛔ Giving up on year {year} after {MAX_RETRIES} attempts")
                        await browser.close()
                        return  # stop entire script safely

        await browser.close()


if __name__ == "__main__":
    asyncio.run(scrape())
