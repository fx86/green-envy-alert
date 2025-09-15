import sys
import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

load_dotenv()

PARENT_FOLDER = Path(__file__).parent.parent
sys.path.append(str(PARENT_FOLDER))

# Configuration settings
PRODUCT_URL = "https://nvidia.onlinestpl.co.in/product/nvidia-geforce-rtx-5090"
EMAIL_RECIPIENTS = os.getenv('EMAIL_RECIPIENTS', '')

def send_alert_email(product_url):
    import requests
    from datetime import datetime

    sendune_api_key = os.getenv('EMAIL_GPU_TEMPLATE_KEY')
    if not sendune_api_key:
        logging.error("Sendune API key not found in environment variables")
        return False
        
    if not EMAIL_RECIPIENTS:
        logging.error("No email recipients configured")
        return False

    headers = {
        'Content-Type': 'application/json',
        'template-key': f'{sendune_api_key}'
    }

    today = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    subject = f"ALERT: Product Available for Purchase - {today}"
    summary_html = f'<li><a href="{product_url}">{product_url}</a> is now available for purchase!</li>'

    payload = {
        'subject': subject,
        'email': EMAIL_RECIPIENTS,
        'email_body': summary_html
    }

    try:
        response = requests.post(
            'https://api.sendune.com/send-email',
            headers=headers,
            json=payload
        )
        logging.info(f"Sendune API response: {response.status_code} {response.text}")
        if response.status_code == 200:
            logging.info("Alert email sent successfully.")
            return True
        else:
            logging.error(f"Failed to send alert email. Status code: {response.status_code}")
            return False
    except Exception as e:
        logging.error(f"Error sending alert email: {e}")
        return False

def check_product_available_using_selenium():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.common.exceptions import NoSuchElementException

    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    driver = webdriver.Chrome(options=options)

    try:
        driver.get(PRODUCT_URL)
        # Try to find "Add to Cart" or "Buy Now" button
        try:
            add_to_cart = driver.find_element(By.XPATH, "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'add to cart') or contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'buy now')]")
            if add_to_cart.is_enabled():
                logging.info("Product can be purchased!")
                send_alert_email(PRODUCT_URL)
                return True
            else:
                logging.info("Product cannot be purchased (button disabled).")
                return False
        except NoSuchElementException:
            logging.info("Product cannot be purchased (button not found).")
            return False
    finally:
        driver.quit()

def check_product_available():
    import requests
    from bs4 import BeautifulSoup

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        response = requests.get(PRODUCT_URL, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Look for add to cart or buy now buttons
        button_patterns = [
            'add to cart',
            'buy now',
            'purchase',
            'order now'
        ]
        
        # Check for buttons with these text patterns
        buttons = soup.find_all('button')
        for button in buttons:
            button_text = button.get_text(strip=True).lower()
            if any(pattern in button_text for pattern in button_patterns):
                # Check if button is disabled
                if button.get('disabled') or 'disabled' in button.get('class', []):
                    logging.info("Product cannot be purchased (button disabled).")
                    return False
                else:
                    logging.info("Product can be purchased!")
                    return True
        
        # Also check for input elements (some sites use input type="submit")
        inputs = soup.find_all('input', type=['submit', 'button'])
        for inp in inputs:
            input_value = inp.get('value', '').lower()
            if any(pattern in input_value for pattern in button_patterns):
                if inp.get('disabled') or 'disabled' in inp.get('class', []):
                    logging.info("Product cannot be purchased (input disabled).")
                    return False
                else:
                    logging.info("Product can be purchased!")
                    return True
        
        # Check for out of stock indicators
        out_of_stock_patterns = [
            'out of stock',
            'sold out',
            'unavailable',
            'not available',
            'coming soon'
        ]
        
        page_text = soup.get_text().lower()
        if any(pattern in page_text for pattern in out_of_stock_patterns):
            logging.info("Product is out of stock.")
            return False
        
        logging.warning("Product availability unclear - no clear purchase button found.")
        return False
            
    except requests.RequestException as e:
        logging.error(f"Error fetching product page: {e}")
        return False
    except Exception as e:
        logging.error(f"Error parsing product page: {e}")
        return False

def main():
    """Main execution function to check product availability and send alerts if needed."""
    logging.info(f"Checking availability for {PRODUCT_URL}")
    
    # Try standard method first
    available = check_product_available()
    
    # If result is unclear or failed, try with Selenium as fallback
    if not available:
        logging.info("Standard check did not detect availability, trying with Selenium...")
        available = check_product_available_using_selenium()
    
    if available:
        logging.info("Product is available! Sending alert email...")
        email_sent = send_alert_email(PRODUCT_URL)
        if email_sent:
            logging.info("Alert successfully sent.")
        else:
            logging.error("Failed to send alert.")
    else:
        logging.info("Product is not available at this time.")
    
    return available

if __name__ == "__main__":
    main()