from typing import List, Optional

from fastapi import FastAPI, HTTPException

# Create a FastAPI instance
app = FastAPI()


# Sample in-memory "database" for Day 2 exercises
products = [
    {"id": 1, "name": "Apple", "category": "grocery", "price": 0.5},
    {"id": 2, "name": "Banana", "category": "grocery", "price": 0.3},
    {"id": 3, "name": "Laptop", "category": "electronics", "price": 999.99},
    {"id": 4, "name": "Headphones", "category": "electronics", "price": 199.99},
]


# Define a GET route at the root path "/"
@app.get("/")
def read_root():
    return {"message": "Hello World"}


@app.get("/products/{product_id}")
def get_product(product_id: int):
    """Retrieve a product by its integer ID.

    Returns 404 if the product is not found.
    """
    for p in products:
        if p["id"] == product_id:
            return p
    raise HTTPException(status_code=404, detail="Product not found")


@app.get("/products", response_model=List[dict])
def list_products(category: Optional[str] = None, limit: int = 10):
    """List products, optionally filtered by category and limited in length.

    - /products -> returns up to `limit` products
    - /products?category=grocery -> returns grocery products
    - /products?category=electronics&limit=1 -> returns one electronics product
    """
    results = products
    if category:
        results = [p for p in results if p.get("category") == category]
    # enforce non-negative limit
    if limit < 0:
        limit = 0
    return results[:limit]


# If this script is run directly, start the FastAPI server
if __name__ == "__main__":
    import uvicorn

    # Run the application using uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)