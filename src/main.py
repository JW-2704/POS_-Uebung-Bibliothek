
import uvicorn
from fastapi import FastAPI

from routers.book import router as book_router
from routers.loan import router as loan_router

app = FastAPI(
    title="Books API",
    description="Library",
    version="1.0.0"
)

app.include_router(book_router)
app.include_router(loan_router)


@app.get("/")
def root():
    return {
        "message": "Hello to my World\n Besuche /docs für die Swagger-UI"
    }


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)