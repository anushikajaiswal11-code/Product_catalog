from typing import Optional, List
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, HttpUrl
import asyncio

# Import existing in-memory products from main.py so we preserve the Day 1/Day 2 data

from main import products  # type: ignore

app = FastAPI(title="Day3_and_Day4_API")

# ------------------ Day 3: Pydantic models & POST endpoints ------------------

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    description: Optional[str] = None
    piclink: Optional[HttpUrl] = None

class Product(ProductCreate):
    id: int

# In-memory students "table"
students: List[dict] = []

class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1)
    age: Optional[int] = None
    major: Optional[str] = None
    email: Optional[str] = None

class Student(StudentCreate):
    id: int


@app.post("/products", response_model=Product, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate):
    """Validate and store a new product using Pydantic model.

    The new product ID is auto-generated from existing `products` imported from `main.py`.
    """
    new_id = max((p["id"] for p in products), default=0) + 1
    new_prod = payload.dict()
    new_prod["id"] = new_id
    products.append(new_prod)
    return new_prod


@app.post("/students", response_model=Student, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate):
    """Accept and store new student data using Pydantic validation."""
    new_id = max((s["id"] for s in students), default=0) + 1
    item = payload.dict()
    item["id"] = new_id
    students.append(item)
    return item


# ------------------ Day 4: Asynchronous programming ------------------

@app.get("/long-task")
async def long_task(duration: int = 3):
    """Simulate a time-consuming task using asyncio.sleep.

    This endpoint is asynchronous and will not block the event loop.
    Using `?duration=5` to change how long the simulated task runs (seconds).
    """
    # simulate I/O-bound work
    await asyncio.sleep(duration)
    return {"status": "done", "slept_seconds": duration}


@app.get("/parallel-tasks")
async def parallel_tasks(n: int = 3):
    """Run N small async tasks concurrently (demonstrates asyncio.gather)."""
    async def work(i: int):
        await asyncio.sleep(1)
        return {"task": i, "result": i * 2}

    results = await asyncio.gather(*(work(i) for i in range(n)))
    return {"results": results}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001, reload=True)
