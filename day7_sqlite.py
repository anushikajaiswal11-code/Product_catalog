import sqlite3
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, Field

DB_PATH = "products.db"

app = FastAPI(title="Day7_SQLite_CRUD")


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    description: str | None = None


class Product(ProductCreate):
    id: int


def init_db() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                description TEXT
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


@app.on_event("startup")
def startup():
    init_db()


@app.get("/products", response_model=List[Product])
def list_products(conn: sqlite3.Connection = Depends(get_db)):
    cur = conn.execute("SELECT id, name, category, price, description FROM products")
    rows = cur.fetchall()
    return [dict(r) for r in rows]


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int, conn: sqlite3.Connection = Depends(get_db)):
    cur = conn.execute("SELECT id, name, category, price, description FROM products WHERE id = ?", (product_id,))
    row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product id={product_id} not found")
    return dict(row)


@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, conn: sqlite3.Connection = Depends(get_db)):
    cur = conn.execute(
        "INSERT INTO products (name, category, price, description) VALUES (?, ?, ?, ?)",
        (payload.name, payload.category, payload.price, payload.description),
    )
    conn.commit()
    new_id = cur.lastrowid
    cur = conn.execute("SELECT id, name, category, price, description FROM products WHERE id = ?", (new_id,))
    return dict(cur.fetchone())


@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: int, payload: ProductCreate, conn: sqlite3.Connection = Depends(get_db)):
    cur = conn.execute("SELECT id FROM products WHERE id = ?", (product_id,))
    if cur.fetchone() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product id={product_id} not found")

    conn.execute(
        "UPDATE products SET name = ?, category = ?, price = ?, description = ? WHERE id = ?",
        (payload.name, payload.category, payload.price, payload.description, product_id),
    )
    conn.commit()
    cur = conn.execute("SELECT id, name, category, price, description FROM products WHERE id = ?", (product_id,))
    return dict(cur.fetchone())


@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, conn: sqlite3.Connection = Depends(get_db)):
    cur = conn.execute("SELECT id FROM products WHERE id = ?", (product_id,))
    if cur.fetchone() is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product id={product_id} not found")
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    return None


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8007, reload=False)
