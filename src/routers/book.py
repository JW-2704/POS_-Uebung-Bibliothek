
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response
from fastapi_restful.cbv import cbv
from pydantic import BaseModel

JSON_FILE = Path(__file__).parent.parent.parent / "04-01_library_testdata_v2.json"

router = APIRouter(prefix="", tags=["Book"])


def load_data():
    with open(JSON_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with open(JSON_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


class CreateBookRequest(BaseModel):
    isbn: str
    title: str
    author: str
    publisher: str
    publishedYear: int
    isAvailable: bool = True


class ResponseBook(CreateBookRequest):
    id: int


@cbv(router)
class BookAPI:

    @router.get("/books", response_model=list[ResponseBook])
    def get_books(self, q: str | None = None):
        books = load_data()["books"]

        if q is None:
            return books

        query = q.lower()

        return [
            book for book in books
            if query in book["title"].lower()
               or query in book["author"].lower()
               or query in book["isbn"].lower()
        ]

    @router.get("/books/{id}", response_model=ResponseBook)
    def get_book_by_id(self, id: int):
        data = load_data()

        for book in data["books"]:
            if book["id"] == id:
                return book

        raise HTTPException(status_code=404, detail="Book not found")

    @router.post("/books", response_model=ResponseBook, status_code=201)
    def create_book(self, book: CreateBookRequest):
        data = load_data()

        new_id = max((b["id"] for b in data["books"]), default=0) + 1

        new_book = {"id": new_id, **book.model_dump()}

        data["books"].append(new_book)
        save_data(data)

        return new_book

    @router.delete("/books/{id}", status_code=204)
    def delete_book(self, id: int):
        data = load_data()

        for index, book in enumerate(data["books"]):
            if book["id"] == id:
                data["books"].pop(index)
                save_data(data)
                return Response(status_code=204)

        raise HTTPException(status_code=404, detail="Book not found")
