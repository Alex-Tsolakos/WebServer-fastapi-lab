# api/app/main.py: REST API για τη βάση bookstore
#
# Το container "api" τρέχει αυτό το αρχείο με fastapi dev, οπότε κάθε αποθήκευση
# φαίνεται αμέσως στο:  http://localhost:8001/api/docs
#
#   Βήμα 1  GET /api/hello
#   Βήμα 2  database.py, models.py και GET /api/books/{book_id}
#   Βήμα 3  GET /api/books με αναζήτηση, ταξινόμηση και σελιδοποίηση
#   Βήμα 4  POST, PATCH, DELETE και απάντηση 503 όταν η βάση δεν απαντά
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from sqlmodel import Session, col, func, or_, select

from .database import get_session
from .models import Book, BookCreate, BookPublic, BooksPage, BookUpdate

app = FastAPI(
    title="Bookstore API",
    description="REST API για τη βάση bookstore, με FastAPI και SQLModel.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

# Όλα τα endpoints έχουν το πρόθεμα /api, ώστε ο Nginx να τα ξεχωρίζει
# από τις σελίδες PHP.
api = APIRouter(prefix="/api")

# Κάθε endpoint που θέλει βάση δηλώνει μια παράμετρο τύπου SessionDep.
# Το FastAPI καλεί το get_session και δίνει το session στο endpoint.
SessionDep = Annotated[Session, Depends(get_session)]


# ---- Βήμα 4: 503 όταν η βάση δεν απαντά ------------------------------------
# Αν η MySQL είναι σβηστή ή δεν προλαβαίνει να απαντήσει, η SQLAlchemy ρίχνει
# OperationalError. Αντί για ένα 500 (σφάλμα του κώδικά μας) απαντάμε 503
# Service Unavailable: «η υπηρεσία δεν είναι διαθέσιμη, δοκίμασε ξανά αργότερα».
@app.exception_handler(OperationalError)
def database_unavailable(request: Request, exc: OperationalError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "Η βάση δεδομένων δεν είναι διαθέσιμη. Δοκιμάστε ξανά σε λίγο."},
        headers={"Retry-After": "5"},
    )


# ---- Βήμα 1: το πρώτο endpoint ---------------------------------------------
@api.get("/hello", tags=["demo"])
def hello() -> dict[str, str]:
    """Το πιο απλό endpoint: δεν χρειάζεται βάση, επιστρέφει ένα μήνυμα JSON."""
    return {"message": "Γεια σου από το Bookstore API!"}


# ---- Βήμα 3: GET /api/books ------------------------------------------------
# Οι τιμές του sort είναι αυτές που στέλνει η library-api.html.
SortKey = Literal["title", "author", "newest", "oldest"]


@api.get("/books", response_model=BooksPage, tags=["books"])
def list_books(
    session: SessionDep,
    q: Annotated[str | None, Query(description="Αναζήτηση σε τίτλο ή συγγραφέα")] = None,
    sort: Annotated[SortKey, Query(description="Ταξινόμηση")] = "title",
    limit: Annotated[int, Query(ge=1, le=100, description="Πόσα βιβλία ανά σελίδα")] = 20,
    offset: Annotated[int, Query(ge=0, description="Πόσα βιβλία να προσπεραστούν")] = 0,
) -> BooksPage:
    """Λίστα βιβλίων με αναζήτηση (q), ταξινόμηση (sort) και σελιδοποίηση (limit/offset)."""
    where = []
    q = q.strip() if q else ""
    if q:
        # autoescape: τα % και _ που πληκτρολογεί ο χρήστης αναζητούνται ως απλοί χαρακτήρες.
        # Η συρραφή (collation) της βάσης δεν ξεχωρίζει κεφαλαία/πεζά ούτε τόνους.
        where.append(or_(
            col(Book.title).contains(q, autoescape=True),
            col(Book.author).contains(q, autoescape=True),
        ))

    # Βιβλία χωρίς έτος (NULL) πάνε πάντα τελευταία. Η MySQL δεν έχει NULLS LAST,
    # γι' αυτό ταξινομούμε πρώτα με το «είναι NULL;» (false < true).
    year_missing = col(Book.publication_year).is_(None)
    order_by = {
        "title": [col(Book.title), col(Book.id)],
        "author": [col(Book.author), col(Book.title), col(Book.id)],
        "newest": [year_missing, col(Book.publication_year).desc(), col(Book.title), col(Book.id)],
        "oldest": [year_missing, col(Book.publication_year), col(Book.title), col(Book.id)],
    }[sort]

    total = session.exec(select(func.count()).select_from(Book).where(*where)).one()
    books = session.exec(
        select(Book).where(*where).order_by(*order_by).offset(offset).limit(limit)
    ).all()
    return BooksPage(items=books, total=total, limit=limit, offset=offset)


# ---- Βήμα 2: GET /api/books/{book_id} --------------------------------------
@api.get("/books/{book_id}", response_model=BookPublic, tags=["books"])
def get_book(book_id: int, session: SessionDep) -> Book:
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Το βιβλίο δεν βρέθηκε")
    return book


# ---- Βήμα 4: POST, PATCH, DELETE -------------------------------------------
@api.post("/books", response_model=BookPublic, status_code=status.HTTP_201_CREATED, tags=["books"])
def create_book(book_in: BookCreate, session: SessionDep, response: Response) -> Book:
    """Δημιουργεί βιβλίο. Απάντηση 201 Created, με το νέο id και header Location."""
    book = Book.model_validate(book_in)  # BookCreate -> Book (το id το δίνει η βάση)
    session.add(book)
    session.commit()
    session.refresh(book)  # διαβάζει πίσω το id που δόθηκε
    response.headers["Location"] = f"/api/books/{book.id}"
    return book


@api.patch("/books/{book_id}", response_model=BookPublic, tags=["books"])
def update_book(book_id: int, book_in: BookUpdate, session: SessionDep) -> Book:
    """Μερική ενημέρωση: αλλάζουν μόνο τα πεδία που στάλθηκαν στο σώμα."""
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Το βιβλίο δεν βρέθηκε")
    # exclude_unset: κρατάμε μόνο ό,τι έστειλε ο πελάτης (ακόμα και null στο έτος)
    book.sqlmodel_update(book_in.model_dump(exclude_unset=True))
    session.add(book)
    session.commit()
    session.refresh(book)
    return book


@api.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["books"])
def delete_book(book_id: int, session: SessionDep) -> None:
    """Διαγράφει βιβλίο. Επιτυχία = 204 No Content (χωρίς σώμα)."""
    book = session.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Το βιβλίο δεν βρέθηκε")
    session.delete(book)
    session.commit()


# Τα endpoints γράφονται πριν από την app.include_router(api).
app.include_router(api)
