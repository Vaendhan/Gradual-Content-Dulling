from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from time import sleep, time


#SETUP
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.maximize_window()

driver.get("https://www.instagram.com/")
print("👉 Please log in manually (30 seconds)...")
sleep(30)  


#OPEN REELS PAGE
try:
    reels_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.XPATH, '//a[@href="/reels/"]'))
    )
    reels_button.click()
    print("✅ Reels page opened")
except TimeoutException:
    print("❌ Failed to open Reels page. Check if Instagram layout changed.")
    driver.quit()
    exit()


#SESSION TRACKING
session_start = time()
last_reel_url = ""
reels_watched = 0


def is_reels_open():
    #Check if user is still on reels page
    return "reel" in driver.current_url or "reels" in driver.current_url


def next_reel():
    #Simulate pressing ARROW DOWN to move to next reel
    body = driver.find_element(By.TAG_NAME, "body")
    body.send_keys(Keys.ARROW_DOWN)


def inject_popup_ad():
    #Inject an 	Instagram-like ad popup with fade-in and fade-out animation
    driver.execute_script("""
        var existingAd = document.getElementById('reel-ad-popup');
        if (existingAd) existingAd.remove();

        // Create popup container
        var adDiv = document.createElement('div');
        adDiv.id = 'reel-ad-popup';
        adDiv.style.position = 'fixed';
        adDiv.style.top = '35%';
        adDiv.style.left = '25%';
        adDiv.style.width = '50%';
        adDiv.style.padding = '40px';
        adDiv.style.background = '#000';   // black background
        adDiv.style.borderRadius = '20px';
        adDiv.style.border = '3px solid #e1306c';
        adDiv.style.zIndex = '2000';
        adDiv.style.textAlign = 'center';
        adDiv.style.boxShadow = '0 8px 32px rgba(0,0,0,0.8)';
        adDiv.style.animation = 'fadeIn 0.8s ease forwards';

        // Inject CSS keyframes for fade-in and fade-out
        var style = document.createElement('style');
        style.innerHTML = `
            @keyframes fadeIn {
                from { opacity: 0; transform: scale(0.9); }
                to { opacity: 1; transform: scale(1); }
            }
            @keyframes fadeOut {
                from { opacity: 1; transform: scale(1); }
                to { opacity: 0; transform: scale(0.9); }
            }
        `;
        document.head.appendChild(style);

        // Ad text
        var adText = document.createElement('div');
        adText.innerText = '📢 Sponsored Ad: Watch this before your next reel!';
        adText.style.fontSize = '2em';
        adText.style.fontWeight = 'bold';
        adText.style.background = 'linear-gradient(45deg, #feda75, #fa7e1e, #d62976, #962fbf, #4f5bd5)';
        adText.style.webkitBackgroundClip = 'text';
        adText.style.webkitTextFillColor = 'transparent';
        adText.style.marginBottom = '20px';
        adDiv.appendChild(adText);

        // Close button
        var closeBtn = document.createElement('button');
        closeBtn.innerText = '✖ Close Ad';  // ✅ fixed string
        closeBtn.style.fontSize = '1.2em';
        closeBtn.style.padding = '12px 28px';
        closeBtn.style.borderRadius = '30px';
        closeBtn.style.border = 'none';
        closeBtn.style.cursor = 'pointer';
        closeBtn.style.fontWeight = 'bold';
        closeBtn.style.color = 'white';
        closeBtn.style.backgroundImage = 'linear-gradient(45deg, #feda75, #fa7e1e, #d62976, #962fbf, #4f5bd5)';
        closeBtn.style.transition = '0.3s ease';

        // Hover effect
        closeBtn.onmouseover = function() {
            closeBtn.style.opacity = '0.85';
            closeBtn.style.transform = 'scale(1.05)';
        };
        closeBtn.onmouseout = function() {
            closeBtn.style.opacity = '1';
            closeBtn.style.transform = 'scale(1)';
        };

        // Fade-out on click
        closeBtn.onclick = function() {
            adDiv.style.animation = 'fadeOut 0.6s ease forwards';
            setTimeout(function(){ adDiv.remove(); }, 600); // wait for animation
        };
        adDiv.appendChild(closeBtn);

        // Append to page
        document.body.appendChild(adDiv);
    """)
    print("💡 Instagram-styled ad injected with fade-in + fade-out animation.")


#MAIN LOOP
print("⏳ Monitoring reels... Ads will appear after 2 min, every 2 reels.")

while True:
    try:
        if is_reels_open():
            next_reel()  #auto-switch reel
            current_url = driver.current_url
            elapsed = time() - session_start

            # After 2 minutes, start counting reels
            if elapsed > 120 and "reel" in current_url and current_url != last_reel_url:
                reels_watched += 1
                print(f"▶ Reel #{reels_watched} detected: {current_url}")
                last_reel_url = current_url

                # Show ad every 2 reels
                if reels_watched % 2 == 0:
                    sleep(3)
                    inject_popup_ad()

        else:
            print("⚠ Not in reels section.")
    except Exception as e:
        print(f"⚠ Error: {e}")

    sleep(4)  # wait before switching reel
