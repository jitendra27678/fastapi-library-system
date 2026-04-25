from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

# ---------------- HOME ----------------
@app.get("/")
def home():
    return {"message": "Library API is running"}


# ---------------- MODEL ----------------
class Book(BaseModel):
    title: str
    author: str
    price: float = Field(gt=0)
    available: bool = True


# ---------------- DATA ----------------
books = []
borrowed_books = []
history = []


# ---------------- HELPER FUNCTION ----------------
def find_book(book_id: int):
    if 0 <= book_id < len(books):
        return books[book_id]
    return None


# ---------------- BASIC APIs ----------------

# Get all books
@app.get("/books")
def get_books():
    return books


# Get book by ID
@app.get("/books/{book_id}")
def get_book(book_id: int):
    book = find_book(book_id)
    if book:
        return book
    return {"error": "Book not found"}


# Add book
@app.post("/books", status_code=201)
def add_book(book: Book):
    books.append(book)
    return {"message": "Book added successfully"}


# Update book
@app.put("/books/{book_id}")
def update_book(book_id: int, updated_book: Book):
    book = find_book(book_id)
    if book:
        books[book_id] = updated_book
        return {"message": "Book updated"}
    return {"error": "Book not found"}


# Delete book
@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    book = find_book(book_id)
    if book:
        books.pop(book_id)
        return {"message": "Book deleted"}
    return {"error": "Book not found"}


# ---------------- WORKFLOW APIs ----------------

# Borrow book
@app.post("/borrow/{book_id}")
def borrow_book(book_id: int):
    book = find_book(book_id)

    if not book:
        return {"error": "Book not found"}

    if not book.available:
        return {"error": "Book already borrowed"}

    book.available = False
    borrowed_books.append(book)
    history.append(f"Borrowed {book.title}")

    return {"message": "Book borrowed successfully"}


# Return book
@app.post("/return/{book_id}")
def return_book(book_id: int):
    book = find_book(book_id)

    if not book:
        return {"error": "Book not found"}

    if book.available:
        return {"error": "Book already available"}

    book.available = True
    history.append(f"Returned {book.title}")

    return {"message": "Book returned successfully"}


# History
@app.get("/history")
def get_history():
    return history


# ---------------- ADVANCED APIs ----------------

# Search books
@app.get("/books/search")
def search_books(keyword: Optional[str] = Query(None)):
    if keyword:
        return [b for b in books if keyword.lower() in b.title.lower()]
    return books


# Sort books
@app.get("/books/sort")
def sort_books(order: str = "asc"):
    return sorted(books, key=lambda x: x.price, reverse=(order == "desc"))


# Pagination
@app.get("/books/page")
def paginate_books(limit: int = 5, offset: int = 0):
    return books[offset: offset + limit]


# Combined browsing (VERY IMPORTANT)
@app.get("/books/browse")
def browse_books(
    keyword: Optional[str] = None,
    order: str = "asc",
    limit: int = 5,
    offset: int = 0
):
    result = books

    if keyword:
        result = [b for b in result if keyword.lower() in b.title.lower()]

    result = sorted(result, key=lambda x: x.price, reverse=(order == "desc"))

    return result[offset: offset + limit]