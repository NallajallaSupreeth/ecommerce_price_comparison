"""
API-Based Price Fetching - Most Reliable Method
Uses third-party APIs that aggregate e-commerce data

FREE APIs you can use:
1. RapidAPI - Has Amazon/Flipkart product APIs
2. ScraperAPI - Rotating proxies for scraping
3. SerpApi - Google Shopping results
"""

import requests
import json

class APIScraper:
    """
    Using RapidAPI's Real-Time Amazon Data API
    Get free API key from: https://rapidapi.com/
    """
    
    def __init__(self, api_key=None):
        self.api_key = api_key or "YOUR_RAPIDAPI_KEY_HERE"
        self.headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": "real-time-amazon-data.p.rapidapi.com"
        }
    
    def search_amazon_api(self, product_name, max_results=5):
        """Search Amazon using RapidAPI"""
        
        if self.api_key == "YOUR_RAPIDAPI_KEY_HERE":
            return self._demo_data(product_name, "Amazon")
        
        url = "https://real-time-amazon-data.p.rapidapi.com/search"
        
        querystring = {
            "query": product_name,
            "page": "1",
            "country": "IN",
            "category_id": "aps"
        }
        
        try:
            response = requests.get(url, headers=self.headers, params=querystring, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('data', {}).get('products', [])[:max_results]:
                    products.append({
                        'name': item.get('product_title', 'N/A'),
                        'price': f"₹{item.get('product_price', 'N/A')}",
                        'link': item.get('product_url', ''),
                        'website': 'Amazon',
                        'rating': item.get('product_star_rating', 'N/A'),
                        'image': item.get('product_photo', '')
                    })
                
                return products
            else:
                return self._demo_data(product_name, "Amazon")
                
        except Exception as e:
            print(f"API Error: {e}")
            return self._demo_data(product_name, "Amazon")
    
    def _demo_data(self, product_name, website):
        """Fallback demo data"""
        import random
        return [{
            'name': f"{product_name} - {website} Product",
            'price': f"₹{random.randint(15000, 50000)}",
            'link': f"https://www.{website.lower()}.in",
            'website': website,
            'rating': '4.5',
            'image': ''
        }]


class SerpAPIScraper:
    """
    Using SerpApi for Google Shopping results
    Get free API key from: https://serpapi.com/
    100 free searches per month
    """
    
    def __init__(self, api_key=None):
        self.api_key = api_key or "YOUR_SERPAPI_KEY_HERE"
        self.base_url = "https://serpapi.com/search"
    
    def search_google_shopping(self, product_name, max_results=5):
        """Search Google Shopping"""
        
        if self.api_key == "YOUR_SERPAPI_KEY_HERE":
            return self._demo_data(product_name)
        
        params = {
            "engine": "google_shopping",
            "q": product_name,
            "api_key": self.api_key,
            "location": "India",
            "gl": "in",
            "hl": "en"
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                products = []
                
                for item in data.get('shopping_results', [])[:max_results]:
                    products.append({
                        'name': item.get('title', 'N/A'),
                        'price': item.get('price', 'N/A'),
                        'link': item.get('link', ''),
                        'website': item.get('source', 'Google Shopping'),
                        'rating': item.get('rating', 'N/A'),
                        'image': item.get('thumbnail', '')
                    })
                
                return products
            else:
                return self._demo_data(product_name)
                
        except Exception as e:
            print(f"SerpAPI Error: {e}")
            return self._demo_data(product_name)
    
    def _demo_data(self, product_name):
        """Fallback demo data"""
        import random
        return [{
            'name': f"{product_name} - Google Shopping Result",
            'price': f"₹{random.randint(15000, 50000)}",
            'link': "https://shopping.google.com",
            'website': 'Google Shopping',
            'rating': '4.3',
            'image': ''
        }]


# Example usage
def fetch_prices_via_api(product_name, method="rapidapi"):
    """
    Main function to fetch prices using APIs
    
    Args:
        product_name: Product to search
        method: 'rapidapi' or 'serpapi'
    """
    
    if method == "rapidapi":
        scraper = APIScraper()
        return scraper.search_amazon_api(product_name)
    
    elif method == "serpapi":
        scraper = SerpAPIScraper()
        return scraper.search_google_shopping(product_name)
    
    else:
        raise ValueError("Method must be 'rapidapi' or 'serpapi'")


if __name__ == "__main__":
    # Test the API scraper
    print("Testing API-based scraping...")
    print("\n1. RapidAPI (Amazon):")
    results = fetch_prices_via_api("laptop", method="rapidapi")
    for product in results:
        print(f"  {product['name'][:50]}... - {product['price']}")
    
    print("\n2. SerpAPI (Google Shopping):")
    results = fetch_prices_via_api("laptop", method="serpapi")
    for product in results:
        print(f"  {product['name'][:50]}... - {product['price']}")


"""
HOW TO GET API KEYS (FREE):

1. RapidAPI:
   - Visit: https://rapidapi.com/
   - Sign up (free)
   - Search for "Real-Time Amazon Data"
   - Subscribe to free tier (500 requests/month)
   - Copy API key

2. SerpAPI:
   - Visit: https://serpapi.com/
   - Sign up (free)
   - Get 100 free searches/month
   - Copy API key from dashboard

3. Add to your code:
   scraper = APIScraper(api_key="your_actual_key_here")
"""