from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import csv, time, random

# === CONFIG ===
CHROMEDRIVER_PATH = r"C:\chromedriver-win64\chromedriver.exe"
URL = "https://www.flipkart.com/samsung-galaxy-s24-fe-5g-graphite-128-gb/product-reviews/itme960199e26f23?pid=MOBH4ZG33EBNZKS7&lid=LSTMOBH4ZG33EBNZKS751CITE&marketplace=FLIPKART"
OUTPUT_FILE = "flipkart_1000_reviews.csv"
TARGET_COUNT = 500  # number of reviews to collect

# === CHROME SETUP ===
options = Options()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")
options.add_argument("--lang=en-US,en;q=0.9")
options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

service = Service(CHROMEDRIVER_PATH)
driver = webdriver.Chrome(service=service, options=options)

print("🚀 Opening Flipkart reviews page...")
driver.get(URL)

# === WAIT UNTIL REVIEWS LOAD ===
WebDriverWait(driver, 25).until(
    EC.presence_of_element_located((By.CSS_SELECTOR, "div.ZmyHeo"))
)
time.sleep(2)

# === SCRAPING LOOP ===
page = 1
reviews_data = []

while len(reviews_data) < TARGET_COUNT:
    print(f"\n📄 Scraping Page {page}... ({len(reviews_data)}/{TARGET_COUNT})")
    time.sleep(random.uniform(2, 4))

    # Click all 'READ MORE' buttons
    read_more_buttons = driver.find_elements(By.CSS_SELECTOR, "span.b4x-fr")
    print(f"🖱️ Expanding {len(read_more_buttons)} 'READ MORE' buttons...")
    for btn in read_more_buttons:
        try:
            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
            time.sleep(0.3)
            driver.execute_script("arguments[0].click();", btn)
            time.sleep(0.3)
        except Exception:
            continue

    # Extract reviews on the current page
    ratings = driver.find_elements(By.CSS_SELECTOR, "div.ipqd2A")
    titles = driver.find_elements(By.CSS_SELECTOR, "p.z9E0IG")
    review_blocks = driver.find_elements(By.CSS_SELECTOR, "div.ZmyHeo")

    count_this_page = 0

    for i in range(min(len(review_blocks), 10)):  # usually 10 per page
        if len(reviews_data) >= TARGET_COUNT:
            break

        rating = ratings[i].text.strip() if i < len(ratings) else ""
        title = titles[i].text.strip() if i < len(titles) else ""
        review_div = review_blocks[i].find_element(By.XPATH, "./div")
        review = review_div.text.strip().replace("READ MORE", "")

        if review:
            reviews_data.append([rating, title, review])
            count_this_page += 1

    print(f"✅ Collected {count_this_page} reviews from page {page}.")

    # Try clicking the "Next" button
    try:
        next_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//span[text()='Next']"))
        )
        driver.execute_script("arguments[0].scrollIntoView();", next_button)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", next_button)
        page += 1
        time.sleep(random.uniform(2, 4))
    except Exception:
        print("🚫 No more pages found or Next button missing.")
        break

# === SAVE TO CSV ===
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["Rating", "Title", "Review"])
    writer.writerows(reviews_data)

print(f"\n🎉 Done! Scraped {len(reviews_data)} total reviews.")
print(f"💾 Saved in {OUTPUT_FILE}")

driver.quit()
