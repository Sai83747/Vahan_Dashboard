# scripts/final_test.py

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
import time

def final_test():
    """Opens the VAHAN page and waits for manual inspection."""
    
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    
    service = ChromeService(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    
    print("➡️ Navigating to URL...")
    driver.get("https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml")
    print("✅ URL loaded.")
    
    print("\n--- MANUAL INSPECTION ---")
    print("The browser window is now open and will wait for 5 minutes.")
    print("Please look at the browser window. Do you see:")
    print("  - A CAPTCHA challenge (like an 'I'm not a robot' checkbox)?")
    print("  - An 'Access Denied' message?")
    print("  - A completely blank page where the dashboard should be?")
    
    # Wait for a long time for you to look
    time.sleep(3000) 
    
    driver.quit()
    print("\nTest finished.")

if __name__ == "__main__":
    final_test()