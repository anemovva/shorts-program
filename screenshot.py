import PIL.Image
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import time
import PIL
from PIL import Image



redditlink = 'https://www.reddit.com/r/AmItheAsshole/comments/gr8bp3/aita_for_suing_my_girlfriend_after_she_had_my/'
redditlink = 'https://www.reddit.com/r/amiwrong/comments/1g8u85z/am_i_wrong_for_exposing_my_boyfriend_after_i/'
redditlink = 'https://www.reddit.com/r/AmItheAsshole/comments/1hb0dpx/aita_for_refusing_to_babysit_after_my_sister/'

service = webdriver.ChromeService()  # Replace with the path to your WebDriver
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")  # Optional: Start browser maximized
# Set dimensions to 1080x2160
options.add_argument("--window-size=1080,2160")
# Headless mode
# options.add_argument("--headless")  # Optional: Run in headless mode to avoid opening a browser window
driver = webdriver.Chrome(service=service, options=options)

try:
    # Navigate to the Reddit post
    reddit_url = redditlink  # Replace with the actual post URL
    driver.get(reddit_url)
    
    # Wait for the page to load
    time.sleep(5)  # Adjust as needed; better to use WebDriverWait for dynamic content

    # Locate the post element (optional, depending on the scope of the screenshot)
    # Its not a div, its called shreddit-post
    post_element = driver.find_element(By.CSS_SELECTOR, "shreddit-post.block")
    # Take a screenshot of the specific element (optional)
    post_element.screenshot("reddit_post.png")

    # Get the height of the first div in the post_element and the first h1. This will be the height of the title card
    title_card_height = driver.execute_script(
        "return document.querySelector('shreddit-post.block > div').offsetHeight"
    )
    title_card_height /= 2
    title_card_height += driver.execute_script(
        "return document.querySelector('shreddit-post.block > div').clientHeight"
    )
    # Add actual height of h1 instead of offsetHeight
    title_card_height += driver.execute_script(
        "return document.querySelector('shreddit-post.block > h1').clientHeight"
    )
    # Crp the "reddit_post.png" to only include the title card with pillow
    image = Image.open("reddit_post.png")
    title_card = image.crop((0, 0, image.width, title_card_height))
    # Save
    title_card.save("reddit_title_card.png")

    print("Screenshot taken successfully!")

finally:
    driver.quit()