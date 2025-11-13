"""
Data processing module for testing.
"""
from typing import Dict, List, Any


class DataProcessor:
    """Process and transform data."""

    def __init__(self):
        """Initialize the data processor."""
        self.data_cache: Dict[str, Any] = {}

    def process_records(self, records: List[Dict]) -> List[Dict]:
        """
        Process a list of records.

        This method has higher complexity to test cyclomatic complexity metrics.
        """
        results = []
        for record in records:
            if not record:
                continue

            if 'type' not in record:
                record['type'] = 'unknown'

            if record['type'] == 'user':
                processed = self._process_user(record)
            elif record['type'] == 'order':
                processed = self._process_order(record)
            elif record['type'] == 'product':
                processed = self._process_product(record)
            else:
                processed = record.copy()

            if processed:
                results.append(processed)

        return results

    def _process_user(self, record: Dict) -> Dict:
        """Process a user record."""
        user = record.copy()
        if 'name' in user:
            user['name'] = user['name'].strip().title()
        if 'email' in user:
            user['email'] = user['email'].lower()
        return user

    def _process_order(self, record: Dict) -> Dict:
        """Process an order record."""
        order = record.copy()
        if 'total' in order:
            order['total'] = round(order['total'], 2)
        if 'items' in order:
            order['item_count'] = len(order['items'])
        return order

    def _process_product(self, record: Dict) -> Dict:
        """Process a product record."""
        product = record.copy()
        if 'price' in product:
            product['price'] = round(product['price'], 2)
        if 'name' in product:
            product['name'] = product['name'].strip()
        return product

    def cache_data(self, key: str, value: Any):
        """Cache data for later retrieval."""
        self.data_cache[key] = value

    def get_cached(self, key: str) -> Any:
        """Retrieve cached data."""
        return self.data_cache.get(key)
