import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote_plus

class AmazonScraper:
    def __init__(self):
        self.base_url = "https://www.amazon.in/s?k="
        # Rotate between different user agents
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]
        self.headers = {
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,hi;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'Referer': 'https://www.google.com/',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
    def scrape(self, product_name, max_results=5):
        """
        Scrape Amazon for product prices
        """
        try:
            # Random delay
            time.sleep(random.uniform(2, 4))
            
            # Construct search URL
            search_url = self.base_url + quote_plus(product_name)
            
            # Make request
            response = self.session.get(search_url, headers=self.headers, timeout=15)
            
            if response.status_code != 200:
                print(f"Amazon returned status code: {response.status_code}")
                return self._get_fallback_data(product_name)
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            products = []
            
            # Method 1: Try main product grid structure
            product_containers = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            if not product_containers:
                # Method 2: Alternative structure
                product_containers = soup.find_all('div', {'class': 's-result-item'})
            
            for container in product_containers[:max_results]:
                try:
                    # Skip sponsored or ad results
                    if container.find('span', string='Sponsored'):
                        continue
                    
                    # Extract product name
                    name_elem = container.find('h2', {'class': 'a-size-mini'}) or \
                               container.find('span', {'class': 'a-size-medium'}) or \
                               container.find('span', {'class': 'a-size-base-plus'})
                    
                    if not name_elem:
                        continue
                    
                    product_name_text = name_elem.get_text(strip=True)
                    
                    # Extract link
                    link_elem = container.find('a', {'class': 'a-link-normal s-no-outline'})
                    product_link = "https://www.amazon.in" + link_elem.get('href', '') if link_elem else ""
                    
                    # Extract price - Amazon has multiple price formats
                    price_elem = container.find('span', {'class': 'a-price-whole'})
                    
                    if not price_elem:
                        # Try alternative price location
                        price_elem = container.find('span', {'class': 'a-offscreen'})
                    
                    if not price_elem:
                        continue
                    
                    price_text = price_elem.get_text(strip=True)
                    
                    # Ensure price has currency symbol
                    if '₹' not in price_text:
                        price_text = '₹' + price_text
                    
                    products.append({
                        'name': product_name_text,
                        'price': price_text,
                        'link': product_link,
                        'website': 'Amazon'
                    })
                    
                except Exception as e:
                    print(f"Error parsing individual product: {e}")
                    continue
            
            if products:
                return products
            else:
                print("No products found on Amazon, using fallback data")
                return self._get_fallback_data(product_name)
                
        except requests.exceptions.Timeout:
            print("Amazon request timeout")
            return self._get_fallback_data(product_name)
        except Exception as e:
            print(f"Amazon scraping error: {e}")
            return self._get_fallback_data(product_name)
    
    def _get_fallback_data(self, product_name):
        """Return demo data when scraping fails"""
        return [{
            'name': f"{product_name} (Demo Product)",
            'price': '₹' + str(random.randint(16000, 52000)),
            'link': 'https://www.amazon.in',
            'website': 'Amazon'
        }]


def scrape_amazon(product_name):
    """Main function to be called from app.py"""
    scraper = AmazonScraper()
    return scraper.scrape(product_name)


if __name__ == "__main__":
    # Test the scraper
    results = scrape_amazon("laptop")
    for product in results:
        print(f"Name: {product['name']}")
        print(f"Price: {product['price']}")
        print(f"Link: {product['link']}")
        print("-" * 50)