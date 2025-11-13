#!/usr/bin/env python3
"""
Rheumatology Medicine Price Comparison Tool

This tool helps find competitive prices for rheumatology medications from various sources.
It includes web scraping capabilities and API integrations where available.
"""

import json
import requests
from bs4 import BeautifulSoup
import time
import csv
from typing import List, Dict, Optional
import urllib.parse
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class MedicinePriceComparator:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })

    def load_medicines(self, filepath: str = 'medicines_list.json') -> List[Dict]:
        """Load medicines from JSON file."""
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Medicine list file {filepath} not found")
            return []

    def search_goodrx_prices(self, medicine_name: str, active_ingredient: str) -> Dict:
        """Search GoodRx for medicine prices."""
        try:
            # Clean the medicine name for search
            search_term = active_ingredient.lower().replace(' ', '-')
            url = f"https://www.goodrx.com/{search_term}"

            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Extract price information (structure may vary)
                prices = []
                price_elements = soup.find_all('span', class_='price')

                for price_elem in price_elements[:5]:  # Get first 5 prices
                    price_text = price_elem.get_text().strip()
                    if '$' in price_text:
                        prices.append(price_text)

                return {
                    'source': 'GoodRx',
                    'url': url,
                    'prices': prices,
                    'status': 'success' if prices else 'no_prices_found'
                }
        except Exception as e:
            logger.error(f"Error searching GoodRx for {medicine_name}: {str(e)}")
            return {'source': 'GoodRx', 'status': 'error', 'error': str(e)}

    def search_drugs_com_prices(self, medicine_name: str, active_ingredient: str) -> Dict:
        """Search Drugs.com for medicine prices."""
        try:
            search_term = urllib.parse.quote(active_ingredient)
            url = f"https://www.drugs.com/price-guide/{search_term}"

            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Extract pricing information
                price_info = {}
                price_table = soup.find('table', class_='price-guide-table')

                if price_table:
                    rows = price_table.find_all('tr')[1:]  # Skip header
                    for row in rows[:5]:  # Get first 5 entries
                        cells = row.find_all('td')
                        if len(cells) >= 3:
                            pharmacy = cells[0].get_text().strip()
                            price = cells[1].get_text().strip()
                            price_info[pharmacy] = price

                return {
                    'source': 'Drugs.com',
                    'url': url,
                    'prices': price_info,
                    'status': 'success' if price_info else 'no_prices_found'
                }
        except Exception as e:
            logger.error(f"Error searching Drugs.com for {medicine_name}: {str(e)}")
            return {'source': 'Drugs.com', 'status': 'error', 'error': str(e)}

    def search_pharmacychecker_prices(self, medicine_name: str, active_ingredient: str) -> Dict:
        """Search PharmacyChecker for international prices."""
        try:
            search_term = urllib.parse.quote(active_ingredient)
            url = f"https://www.pharmacychecker.com/generic/{search_term}/"

            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')

                # Extract international pricing
                prices = []
                price_elements = soup.find_all('div', class_='price-cell')

                for price_elem in price_elements[:5]:
                    price_text = price_elem.get_text().strip()
                    if '$' in price_text:
                        prices.append(price_text)

                return {
                    'source': 'PharmacyChecker',
                    'url': url,
                    'prices': prices,
                    'status': 'success' if prices else 'no_prices_found'
                }
        except Exception as e:
            logger.error(f"Error searching PharmacyChecker for {medicine_name}: {str(e)}")
            return {'source': 'PharmacyChecker', 'status': 'error', 'error': str(e)}

    def get_medicine_prices(self, medicine: Dict) -> Dict:
        """Get prices for a single medicine from all sources."""
        medicine_name = medicine['name']
        active_ingredient = medicine['active_ingredient']

        logger.info(f"Searching prices for: {medicine_name}")

        results = {
            'medicine': medicine_name,
            'active_ingredient': active_ingredient,
            'uom': medicine['uom'],
            'sources': []
        }

        # Search various sources
        sources = [
            self.search_goodrx_prices,
            self.search_drugs_com_prices,
            self.search_pharmacychecker_prices
        ]

        for search_func in sources:
            try:
                result = search_func(medicine_name, active_ingredient)
                results['sources'].append(result)
                time.sleep(2)  # Be respectful to the websites
            except Exception as e:
                logger.error(f"Error with search function {search_func.__name__}: {str(e)}")

        return results

    def compare_all_medicines(self, limit: Optional[int] = None) -> List[Dict]:
        """Compare prices for all medicines."""
        medicines = self.load_medicines()
        if not medicines:
            logger.error("No medicines loaded")
            return []

        if limit:
            medicines = medicines[:limit]

        results = []
        total = len(medicines)

        for i, medicine in enumerate(medicines, 1):
            logger.info(f"Processing {i}/{total}: {medicine['name']}")
            result = self.get_medicine_prices(medicine)
            results.append(result)

            # Add delay between requests
            if i < total:
                time.sleep(3)

        return results

    def save_results(self, results: List[Dict], filename: str = 'price_comparison_results.json'):
        """Save results to JSON file."""
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)
        logger.info(f"Results saved to {filename}")

    def generate_csv_report(self, results: List[Dict], filename: str = 'price_comparison_report.csv'):
        """Generate a CSV report with the best prices found."""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Medicine', 'Active Ingredient', 'UOM', 'Best Price Source', 'Best Price', 'All Sources Found']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()

            for result in results:
                best_price = "N/A"
                best_source = "None"
                all_sources = []

                for source in result['sources']:
                    if source and source.get('status') == 'success' and source.get('prices'):
                        all_sources.append(source['source'])
                        # Try to extract the lowest price
                        prices = source['prices']
                        if isinstance(prices, list) and prices:
                            # Simple price extraction (you may need to improve this)
                            price_str = prices[0]
                            if best_price == "N/A":
                                best_price = price_str
                                best_source = source['source']
                        elif isinstance(prices, dict) and prices:
                            # Handle dictionary prices (like from Drugs.com)
                            price_values = list(prices.values())
                            if price_values:
                                price_str = price_values[0]
                                if best_price == "N/A":
                                    best_price = price_str
                                    best_source = source['source']

                writer.writerow({
                    'Medicine': result['medicine'],
                    'Active Ingredient': result['active_ingredient'],
                    'UOM': result['uom'],
                    'Best Price Source': best_source,
                    'Best Price': best_price,
                    'All Sources Found': ', '.join(all_sources)
                })

        logger.info(f"CSV report saved to {filename}")

def main():
    """Main function to run the price comparison."""
    comparator = MedicinePriceComparator()

    # For demonstration, let's process first 5 medicines
    logger.info("Starting price comparison for rheumatology medicines...")
    results = comparator.compare_all_medicines(limit=5)

    # Save results
    comparator.save_results(results)
    comparator.generate_csv_report(results)

    print("\n=== PRICE COMPARISON SUMMARY ===")
    for result in results:
        print(f"\nMedicine: {result['medicine']}")
        print(f"Active Ingredient: {result['active_ingredient']}")

        successful_sources = [s for s in result['sources'] if s and s.get('status') == 'success']
        if successful_sources:
            print(f"Found prices from {len(successful_sources)} sources:")
            for source in successful_sources:
                print(f"  - {source['source']}: {len(source.get('prices', []))} price entries")
        else:
            print("  No prices found from any source")

if __name__ == "__main__":
    main()