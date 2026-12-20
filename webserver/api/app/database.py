# api/app/database.py: σύνδεση με τη MySQL (Βήμα 2)
#
# Τα στοιχεία σύνδεσης έρχονται από μεταβλητές περιβάλλοντος: το docker-compose.yml
# δίνει στο container "api" το env/mysql.env (MYSQL_ROOT_PASSWORD) και τα
# DB_HOST=mysql, DB_NAME=bookstore. Ως host δεν γράφουμε "localhost" αλλά το όνομα
# του service "mysql": τα containers βλέπουν το ένα το άλλο με το όνομά τους.
import os
from collections.abc import Iterator

from sqlalchemy import URL
from sqlmodel import Session, create_engine

DB_HOST = os.getenv("DB_HOST", "mysql")
DB_NAME = os.getenv("DB_NAME", "bookstore")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_ROOT_PASSWORD", "")
DB_PORT = int(os.getenv("DB_PORT", "3306"))

# URL.create κωδικοποιεί σωστά ειδικούς χαρακτήρες στον κωδικό. Το charset utf8mb4
# χρειάζεται για να διαβάζονται και να γράφονται σωστά τα ελληνικά.
DATABASE_URL = URL.create(
    "mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
    query={"charset": "utf8mb4"},
)

# pool_pre_ping: πριν χρησιμοποιηθεί μια σύνδεση του pool ελέγχεται ότι ζει ακόμα.
# connect_timeout=3: αν η βάση δεν απαντά, το αίτημα αποτυγχάνει σε 3 δευτερόλεπτα
# (και το API απαντά 503) αντί να περιμένει ατέλειωτα.
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=1800,
    connect_args={"connect_timeout": 3},
)


def get_session() -> Iterator[Session]:
    """Dependency του FastAPI: ένα Session ανά αίτημα.

    Το yield δίνει το session στο endpoint. Όταν τελειώσει το αίτημα, εκτελείται
    ό,τι ακολουθεί το yield, δηλαδή το with κλείνει το session και η σύνδεση
    γυρνά στο pool, ακόμα κι αν το endpoint έριξε σφάλμα.
    """
    with Session(engine) as session:
        yield session
