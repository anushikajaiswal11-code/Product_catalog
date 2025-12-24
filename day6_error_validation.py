from typing import Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator

# reuse in-memory products from main.py to preserve Day1/Day2 data
from main import products  # type: ignore

app = FastAPI(title="Day6_Error_Handling_Validation")


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    category: Optional[str] = Field(None, min_length=1)
    price: Optional[float] = Field(None)

    @validator("price")
    def price_must_be_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError("price must be greater than 0")
        return v


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Return a consistent JSON structure for HTTP errors."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"status_code": exc.status_code, "message": exc.detail}},
    )


def find_product(product_id: int) -> Optional[dict]:
    for p in products:
        if p["id"] == product_id:
            return p
    return None


@app.get("/products/{product_id}")
def get_product(product_id: int):
    """Return a product or a 404 with a custom message."""
    p = find_product(product_id)
    if p is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product with id={product_id} not found")
    return p


@app.put("/products/{product_id}")
def update_product(product_id: int, payload: ProductUpdate):
    """Update a product with validation. Returns 404 if not found and 400 on invalid input."""
    p = find_product(product_id)
    if p is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product with id={product_id} not found")

    # apply updates only for set fields
    data = payload.dict(exclude_unset=True)
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields provided to update")

    # enforce additional business rule: name must be unique (if provided)
    new_name = data.get("name")
    if new_name:
        for other in products:
            if other["id"] != product_id and other.get("name") == new_name:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Another product with that name already exists")

    p.update(data)
    return p


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8006, reload=False)
