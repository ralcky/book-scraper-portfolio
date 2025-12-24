import requests
from bs4 import BeautifulSoup
import csv
import time
import random
from urllib.parse import urljoin
import sys

class BookScraper:
    BASE_URL = "http://books.toscrape.com/index.html"
    
    def __init__(self):
        self.session = requests.Session()
        # Spoofing User-Agent to look like a real browser
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })
        self.books = []

    def convert_rating(self, rating_classes):
        """Convert string ratings to integers."""
        ratings_map = {
            "One": 1,
            "Two": 2,
            "Three": 3,
            "Four": 4,
            "Five": 5
        }
        # The star-rating tag has classes like ['star-rating', 'Three']
        for css_class in rating_classes:
            if css_class in ratings_map:
                return ratings_map[css_class]
        return 0

    def clean_price(self, price_str):
        """Remove currency symbol and convert to float using regex."""
        import re
        # Remove anything that isn't a digit or a decimal point
        clean_str = re.sub(r'[^\d.]', '', price_str)
        try:
            return float(clean_str)
        except ValueError:
            return 0.0

    def get_soup(self, url):
        """Fetch URL and return BeautifulSoup object."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            # Use 'html.parser' or 'lxml' if installed. using html.parser for standard library compatibility if lxml missing in minimal env
            return BeautifulSoup(response.text, 'html.parser')
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None

    def scrape_page(self, url):
        """Scrape all books on a single page and return next page URL if passed."""
        print(f"Scraping: {url}")
        soup = self.get_soup(url)
        if not soup:
            return None

        # Find all product pods
        articles = soup.find_all('article', class_='product_pod')
        
        for article in articles:
            book_data = {}
            
            # Title
            # Title is usually in h3 > a['title']
            h3 = article.find('h3')
            a_tag = h3.find('a') if h3 else None
            book_data['Title'] = a_tag['title'] if a_tag and a_tag.has_attr('title') else "Unknown"

            # Price
            price_div = article.find('p', class_='price_color')
            book_data['Price'] = self.clean_price(price_div.text) if price_div else 0.0

            # Availability
            avail_tag = article.find('p', class_='instock availability')
            book_data['Availability'] = avail_tag.text.strip() if avail_tag else "Unknown"

            # Rating
            rating_tag = article.find('p', class_='star-rating')
            book_data['Rating'] = self.convert_rating(rating_tag['class']) if rating_tag else 0

            self.books.append(book_data)

        # Pagination
        next_li = soup.find('li', class_='next')
        if next_li:
            next_link = next_li.find('a')
            if next_link and next_link.has_attr('href'):
                return urljoin(url, next_link['href'])
        
        return None

    def run(self):
        """Main execution loop."""
        current_url = self.BASE_URL
        page_count = 0
        
        while current_url:
            next_url = self.scrape_page(current_url)
            page_count += 1
            
            # Polite delay between 0.5 and 1.5 seconds
            time.sleep(random.uniform(0.5, 1.5))
            
            current_url = next_url
        
        print(f"Scraping complete. Processed {page_count} pages. Found {len(self.books)} books.")
        self.save_to_csv()

    def save_to_csv(self, filename="books_data.csv"):
        """Save extracted data to CSV, removing duplicates if any exist."""
        if not self.books:
            print("No data to save.")
            return

        # Ensure uniqueness just in case (though list shouldn't have dups if logic is correct)
        # We'll use a set of tuples to filter, then convert back
        # However, titles might duplicate, so let's stick to raw list unless exact duplicate row
        
        # Simple de-duplication strategy based on Title + Price
        seen = set()
        unique_books = []
        for book in self.books:
            # Create a unique key
            key = (book['Title'], book['Price'])
            if key not in seen:
                seen.add(key)
                unique_books.append(book)
        
        fieldnames = ["Title", "Price", "Availability", "Rating"]
        
        try:
            with open(filename, mode='w', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(unique_books)
            print(f"Data saved to {filename}")
        except IOError as e:
            print(f"Error saving file: {e}")

if __name__ == "__main__":
    scraper = BookScraper()
    scraper.run()
