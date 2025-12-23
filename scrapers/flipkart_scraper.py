import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote_plus

class FlipkartScraper:
    def __init__(self):
        self.base_url = "https://www.flipkart.com/search?q="
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
        ]
        self.headers = {
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
            'Referer': 'https://www.google.com/',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def scrape(self, product_name, max_results=5):
        """
        Scrape Flipkart for product prices
        """
        try:
            # Add random delay to mimic human behavior
            time.sleep(random.uniform(1, 3))
            
            # Construct search URL
            search_url = self.base_url + quote_plus(product_name)
            
            # Make request
            response = self.session.get(search_url, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                print(f"Flipkart returned status code: {response.status_code}")
                return self._get_fallback_data(product_name)
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            products = []
            
            # Method 1: Try current Flipkart structure (2024-2025)
            product_containers = soup.find_all('div', {'class': '_1AtVbE'})
            
            if not product_containers:
                # Method 2: Alternative class names
                product_containers = soup.find_all('div', {'class': 'CGtC98'})
            
            if not product_containers:
                # Method 3: Try finding by data attributes
                product_containers = soup.find_all('div', attrs={'data-id': True})
            
            for container in product_containers[:max_results]:
                try:
                    # Extract product name
                    name_elem = container.find('a', {'class': 's1Q9rs'}) or \
                               container.find('div', {'class': '_4rR01T'}) or \
                               container.find('a', {'class': 'IRpwTa'})
                    
                    if not name_elem:
                        continue
                    
                    product_name_text = name_elem.get_text(strip=True)
                    product_link = "https://www.flipkart.com" + name_elem.get('href', '') if name_elem.get('href') else ""
                    
                    # Extract price
                    price_elem = container.find('div', {'class': '_30jeq3'}) or \
                                container.find('div', {'class': '_30jeq3 _1_WHN1'}) or \
                                container.find('div', {'class': 'Nx9bqj'})
                    
                    if not price_elem:
                        continue
                    
                    price_text = price_elem.get_text(strip=True)
                    
                    products.append({
                        'name': product_name_text,
                        'price': price_text,
                        'link': product_link,
                        'website': 'Flipkart'
                    })
                    
                except Exception as e:
                    print(f"Error parsing individual product: {e}")
                    continue
            
            if products:
                return products
            else:
                print("No products found, using fallback data")
                return self._get_fallback_data(product_name)
                
        except requests.exceptions.Timeout:
            print("Flipkart request timeout")
            return self._get_fallback_data(product_name)
        except Exception as e:
            print(f"Flipkart scraping error: {e}")
            return self._get_fallback_data(product_name)
    
    def _get_fallback_data(self, product_name):
        """Return demo data when scraping fails"""
        return [{
            'name': f"{product_name} (Demo Product)",
            'price': '₹' + str(random.randint(15000, 50000)),
            'link': 'https://www.flipkart.com',
            'website': 'Flipkart'
        }]


def scrape_flipkart(product_name):
    """Main function to be called from app.py"""
    scraper = FlipkartScraper()
    return scraper.scrape(product_name)


if __name__ == "__main__":
    # Test the scraper
    results = scrape_flipkart("laptop")
    for product in results:
        print(f"Name: {product['name']}")
        print(f"Price: {product['price']}")
        print(f"Link: {product['link']}")
        print("-" * 50)