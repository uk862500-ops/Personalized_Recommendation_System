from .connection import get_connection
from db_operations import (
    get_available_products,
    get_customer_interactions
)

# Test available products
products = get_available_products()

print("\nAVAILABLE PRODUCTS")
print("Total:", len(products))
print(products.head())

# Test customer interactions
customer_id = 1
interactions = get_customer_interactions(customer_id)

print("\nCUSTOMER INTERACTIONS")
print("Customer ID:", customer_id)
print("Previously interacted products:", len(interactions))
print("First 10 products:", interactions[:10])
