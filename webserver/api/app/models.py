# api/app/models.py: τα μοντέλα δεδομένων (Βήμα 2)
#
# Με το SQLModel μία κλάση περιγράφει ταυτόχρονα έναν πίνακα της βάσης και το
# σχήμα JSON που δέχεται/επιστρέφει το API. Έχουμε ξεχωριστές κλάσεις ανά χρήση,
# ώστε ο πελάτης να μη στέλνει ποτέ το id (το δίνει η βάση).
from sqlmodel import Field, SQLModel


class BookBase(SQLModel):
    """Τα πεδία που είναι κοινά σε όλες τις παραλλαγές του βιβλίου."""

    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    publication_year: int | None = Field(default=None)


class Book(BookBase, table=True):
    """Ο πίνακας books της βάσης bookstore."""

    __tablename__ = "books"

    id: int | None = Field(default=None, primary_key=True)


class BookCreate(BookBase):
    """Σώμα του POST /api/books: μόνο τα πεδία του βιβλίου, χωρίς id."""


class BookUpdate(SQLModel):
    """Σώμα του PATCH /api/books/{id}: όλα τα πεδία προαιρετικά (μερική ενημέρωση)."""

    title: str | None = Field(default=None, min_length=1, max_length=255)
    author: str | None = Field(default=None, min_length=1, max_length=255)
    publication_year: int | None = None


class BookPublic(BookBase):
    """Απάντηση του API: το βιβλίο μαζί με το id που του έδωσε η βάση."""

    id: int


class BooksPage(SQLModel):
    """Απάντηση του GET /api/books: μία σελίδα αποτελεσμάτων + το συνολικό πλήθος."""

    items: list[BookPublic]
    total: int
    limit: int
    offset: int
