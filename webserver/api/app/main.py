# api/app/main.py: REST API για τη βάση bookstore
#
# Το εργαστήριο ξεκινά από εδώ. Το container "api" τρέχει αυτό το αρχείο με
# fastapi dev, οπότε κάθε αποθήκευση φαίνεται αμέσως στο:
#   http://localhost:8001/api/docs
#
# Στη διάρκεια του εργαστηρίου θα γράψετε:
#   Βήμα 1  ένα πρώτο endpoint, GET /api/hello
#   Βήμα 2  database.py (σύνδεση με τη MySQL), models.py (η κλάση Book)
#           και το GET /api/books/{book_id}
#   Βήμα 3  το GET /api/books με αναζήτηση, ταξινόμηση και σελιδοποίηση
#   Βήμα 4  POST, PATCH, DELETE και απάντηση 503 όταν η βάση δεν απαντά

from fastapi import APIRouter, FastAPI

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


# Τα endpoints γράφονται εδώ, πριν από την app.include_router(api).


app.include_router(api)
