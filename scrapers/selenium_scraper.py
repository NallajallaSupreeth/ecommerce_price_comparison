"""
Fixed Selenium scraper for Mac (M1/M2/Intel)
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import time
import random
import os

class SeleniumScraper:
    def __init__(self, headless=True):
        """Initialize Selenium WebDriver for Mac"""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument('--headless=new')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Try multiple methods to initialize ChromeDriver
        try:
            # Method 1: Use system Chrome (works on Mac if Chrome is installed)
            chrome_options.binary_location = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
            self.driver = webdriver.Chrome(options=chrome_options)
        except Exception as e1:
            try:
                # Method 2: Let webdriver-manager handle it
                from webdriver_manager.chrome import ChromeDriverManager
                from selenium.webdriver.chrome.service import Service
                
                service = Service(ChromeDriverManager().install())
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            except Exception as e2:
                raise Exception(f"Could not initialize ChromeDriver. Errors: {str(e1)}, {str(e2)}")
        
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.driver.set_page_load_timeout(15)
        
    def scrape_flipkart(self, product_name, max_results=5):
        """Scrape Flipkart using Selenium"""
        try:
            search_url = f"https://www.flipkart.com/search?q={product_name.replace(' ', '+')}"
            self.driver.get(search_url)
            time.sleep(random.uniform(3, 5))
            
            products = []
            product_elements = self.driver.find_elements(By.CSS_SELECTOR, "div._1AtVbE, div.CGtC98, div[data-id]")
            
            for element in product_elements[:max_results]:
                try:
                    name = element.find_element(By.CSS_SELECTOR, "a.s1Q9rs, div._4rR01T, a.IRpwTa, a.wjcEIp").text
                    price = element.find_element(By.CSS_SELECTOR, "div._30jeq3, div.Nx9bqj, div._25b18c").text
                    link_elem = element.find_element(By.TAG_NAME, "a")
                    link = link_elem.get_attribute("href")
                    
                    if name and price:
                        products.append({
                            'name': name,
                            'price': price,
                            'link': link,
                            'website': 'Flipkart'
                        })
                except:
                    continue
            
            return products if products else self._fallback_data(product_name, "Flipkart")
            
        except Exception as e:
            print(f"Selenium Flipkart error: {e}")
            return self._fallback_data(product_name, "Flipkart")
    
    def scrape_amazon(self, product_name, max_results=5):
        """Scrape Amazon using Selenium"""
        try:
            search_url = f"https://www.amazon.in/s?k={product_name.replace(' ', '+')}"
            self.driver.get(search_url)
            time.sleep(random.uniform(3, 5))
            
            products = []
            product_elements = self.driver.find_elements(By.CSS_SELECTOR, "div[data-component-type='s-search-result']")
            
            for element in product_elements[:max_results]:
                try:
                    name = element.find_element(By.CSS_SELECTOR, "h2 span, span.a-size-medium").text
                    price = element.find_element(By.CSS_SELECTOR, "span.a-price-whole, span.a-offscreen").text
                    
                    if '₹' not in price:
                        price = '₹' + price
                    
                    link_elem = element.find_element(By.CSS_SELECTOR, "h2 a, a.a-link-normal")
                    link = link_elem.get_attribute("href")
                    
                    if name and price:
                        products.append({
                            'name': name,
                            'price': price,
                            'link': link,
                            'website': 'Amazon'
                        })
                except:
                    continue
            
            return products if products else self._fallback_data(product_name, "Amazon")
            
        except Exception as e:
            print(f"Selenium Amazon error: {e}")
            return self._fallback_data(product_name, "Amazon")
    
    def _fallback_data(self, product_name, website):
        """Return demo data"""
        return [{
            'name': f"{product_name} (Demo Product from {website})",
            'price': '₹' + str(random.randint(15000, 50000)),
            'link': f'https://www.{website.lower()}.{"in" if website == "Amazon" else "com"}',
            'website': website
        }]
    
    def close(self):
        """Close the browser"""
        try:
            self.driver.quit()
        except:
            pass


def scrape_with_selenium(product_name):
    """Main function to use in app.py"""
    scraper = None
    try:
        scraper = SeleniumScraper(headless=True)
        flipkart_results = scraper.scrape_flipkart(product_name)
        amazon_results = scraper.scrape_amazon(product_name)
        return flipkart_results + amazon_results
    except Exception as e:
        print(f"Selenium initialization failed: {e}")
        # Return fallback data
        return [
            {
                'name': f"{product_name} (Demo - Selenium unavailable)",
                'price': f'₹{random.randint(15000, 50000)}',
                'link': 'https://www.flipkart.com',
                'website': 'Flipkart'
            },
            {
                'name': f"{product_name} (Demo - Selenium unavailable)",
                'price': f'₹{random.randint(15000, 50000)}',
                'link': 'https://www.amazon.in',
                'website': 'Amazon'
            }
        ]
    finally:
        if scraper:
            scraper.close()


if __name__ == "__main__":
    results = scrape_with_selenium("laptop")
    for product in results:
        print(f"{product['website']}: {product['name']}")
        print(f"Price: {product['price']}")
        print("-" * 50)