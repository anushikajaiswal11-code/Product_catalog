from typing import List
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from pydantic import BaseModel, Field


class FakeDB:
    """A very small in-memory 'DB' to demonstrate dependency injection.

    This class is intentionally tiny and not durable. It's only for demo.
    """

    def __init__(self):
        self._items = []

    def list_items(self) -> List[dict]:
        return list(self._items)

    def add_item(self, item: dict) -> dict:
        # simulate auto-increment id
        new_id = max((i["id"] for i in self._items), default=0) + 1
        item_copy = dict(item)
        item_copy["id"] = new_id
        self._items.append(item_copy)
        return item_copy


class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)




@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan handler that sets up shared resources on startup and tears down on shutdown.

    Using the lifespan handler avoids the `on_event` deprecation warning and is the
    recommended pattern in recent FastAPI versions.
    """
    # setup shared FakeDB
    app.state.db = FakeDB()

    # configure a named logger
    logger = logging.getLogger("day5")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    app.state.logger = logger

    yield

    # (teardown could go here if needed)


app = FastAPI(title="Day5_Dependency_Injection", lifespan=lifespan)


def get_db():
    """Dependency that returns the shared FakeDB instance."""
    return app.state.db


def get_logger():
    """Dependency that returns the shared logger."""
    return app.state.logger


@app.get("/items")
@app.get("/items/")
def list_items(db: FakeDB = Depends(get_db)):
    """Return all items from the injected FakeDB."""
    return {"items": db.list_items()}


@app.post("/items", status_code=201)
@app.post("/items/", status_code=201)
def create_item(payload: ItemCreate, db: FakeDB = Depends(get_db), logger: logging.Logger = Depends(get_logger)):
    """Create an item using the injected DB and log the operation using injected logger."""
    item = payload.dict()
    created = db.add_item(item)
    logger.info(f"Created item id={created['id']} name={created['name']}")
    return created


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8005, reload=False)
