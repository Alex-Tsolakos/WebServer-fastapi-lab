# WebServer-fastapi-lab

> Η αφετηρία του εργαστηρίου **REST API με FastAPI**. Περιέχει τον web server του [WebServer-Dockers-ECE](https://github.com/chitiris/WebServer-Dockers-ECE) και ό,τι χρειάζεται για το API: το container `api`, τη βάση `bookstore` και τη σελίδα που θα καλεί το API. Τον κώδικα του API τον γράφετε εσείς στο εργαστήριο, ενότητα [Το εργαστήριο](#το-εργαστήριο).

Εργαστηριακό περιβάλλον για το μάθημα **Δικτυακός Προγραμματισμός** (ενότητα Docker).
Με μία εντολή στήνεται ένας πλήρης web server με **Nginx**, **PHP-FPM**, **MySQL**, **phpMyAdmin** και **FastAPI**, ο καθένας στο δικό του container.

> Χρειάζεστε μόνο **Docker Desktop**. Δεν εγκαθιστάτε PHP, MySQL ή web server στον υπολογιστή σας.

---

## Περιεχόμενα

- [Αρχιτεκτονική](#αρχιτεκτονική)
- [Προαπαιτούμενα](#προαπαιτούμενα)
- [Γρήγορη εκκίνηση](#γρήγορη-εκκίνηση)
- [Έλεγχος λειτουργίας](#έλεγχος-λειτουργίας)
- [Η βάση bookstore](#η-βάση-bookstore)
- [Πώς συνδέεται η PHP με τη βάση](#πώς-συνδέεται-η-php-με-τη-βάση)
- [Το εργαστήριο](#το-εργαστήριο)
- [Δομή του project](#δομή-του-project)
- [Χρήσιμες εντολές](#χρήσιμες-εντολές)

---

## Αρχιτεκτονική

```mermaid
flowchart LR
    B["Browser"] -->|"http://localhost:8088"| N["nginx"]
    N -->|"αρχεία .php (FastCGI :9000)"| P["php-fpm"]
    P -->|"SQL (:3306)"| M[("mysql")]
    B -->|"http://localhost:8085"| A["phpMyAdmin"]
    A -->|"SQL (:3306)"| M
```

| Service      | Image            | Ρόλος                                  | Πρόσβαση από τον υπολογιστή |
|--------------|------------------|----------------------------------------|-----------------------------|
| `nginx`      | `nginx:1.30`     | Web server, σερβίρει τις σελίδες       | http://localhost:8088            |
| `php`        | `php:8.4-fpm`    | Εκτελεί τον κώδικα PHP                 | μόνο εσωτερικά (θύρα 9000)  |
| `mysql`      | `mysql:8.4` (LTS)| Βάση δεδομένων                         | μόνο εσωτερικά (θύρα 3306)  |
| `phpmyadmin` | `phpmyadmin:5.2` | Διαχείριση της βάσης από τον browser   | http://localhost:8085       |
| `api`        | `python:3.13-slim` + FastAPI | REST API για τη βάση `bookstore` | http://localhost:8001/api/docs |

Τα containers βρίσκονται στο ίδιο δίκτυο Docker και βλέπουν το ένα το άλλο **με το όνομα του service**. Γι' αυτό στον κώδικα PHP ο host της βάσης είναι `mysql` και όχι `localhost`.

---

## Προαπαιτούμενα

1. **Windows 10/11 με WSL 2.** Σε PowerShell ως διαχειριστής:
   ```powershell
   wsl --install
   ```
   Κάντε επανεκκίνηση όταν ζητηθεί. Έλεγχος με `wsl -l -v` (η στήλη VERSION πρέπει να δείχνει `2`).
2. **[Docker Desktop](https://www.docker.com/products/docker-desktop/)**, με:
   - *Settings → General → Use the WSL 2 based engine* ενεργοποιημένο
   - *Settings → Resources → WSL integration* ενεργοποιημένο για τη διανομή Ubuntu
   ([οδηγίες](https://docs.docker.com/desktop/features/wsl/))
3. *(Προαιρετικά)* **VS Code** με την επέκταση **WSL**.

> Το Docker Compose περιλαμβάνεται στο Docker Desktop. Η εντολή είναι `docker compose` (με κενό, χωρίς παύλα).

---

## Γρήγορη εκκίνηση

Από το τερματικό του WSL (Ubuntu), μέσα στον φάκελο που περιέχει το project:

```bash
git clone https://github.com/chitiris/WebServer-fastapi-lab.git
cd WebServer-fastapi-lab/webserver
docker compose up -d --build
```

Την πρώτη φορά θα κατέβουν τα images, οπότε χρειάζεται λίγος χρόνος. Το `-d` (detached) αφήνει τα containers να τρέχουν στο background.

> **Προσοχή:** στο Linux τα ονόματα φακέλων διακρίνουν κεφαλαία/πεζά (`WebServer-fastapi-lab` ≠ `WebServer-FastAPI-lab`).

---

## Έλεγχος λειτουργίας

| Διεύθυνση                       | Τι πρέπει να δείτε                                  |
|---------------------------------|-----------------------------------------------------|
| http://localhost:8088                | Τη σελίδα `phpinfo()` με τις πληροφορίες της PHP     |
| http://localhost:8088/mysql.php      | `Connected successfully`                            |
| http://localhost:8085           | Τη σελίδα login του phpMyAdmin                       |

Στοιχεία σύνδεσης phpMyAdmin: **Username:** `root`, **Password:** `123456`

---

## Η βάση bookstore

Στο πρώτο `docker compose up` η MySQL φορτώνει μόνη της το `webserver/bookstore.sql`: δημιουργείται η βάση `bookstore` με τον πίνακα `books` (40 βιβλία, ελληνικά και ξένα). Δεν χρειάζεται import.

Ανοίξτε το **http://localhost:8088/library.php**. Η σελίδα εμφανίζει τα βιβλία σε κάρτες, με **αναζήτηση** σε τίτλο ή συγγραφέα και **ταξινόμηση** (τίτλος, συγγραφέας, έτος). Στο phpMyAdmin (http://localhost:8085) φαίνεται ο πίνακας `books`.

![Η σελίδα library.php με όλα τα βιβλία](docs/screenshots/library.png)

Αναζήτηση με ελληνικούς χαρακτήρες και ταξινόμηση «Νεότερα πρώτα»:

![Αναζήτηση για «Καζαντζάκης» στη library.php](docs/screenshots/library-search.png)

<details>
<summary>Εμφάνιση σε κινητό</summary>
<p align="center">
  <img src="docs/screenshots/library-mobile.png" alt="Η library.php σε οθόνη κινητού" width="300">
</p>
</details>

---

## Πώς συνδέεται η PHP με τη βάση

Στα αρχεία `src/library.php` και `src/mysql.php` κάθε σημείο όπου η σελίδα «μιλάει» με τη βάση έχει σχόλιο **`[ΒΑΣΗ Χ]`**. Αναζητήστε τη λέξη `ΒΑΣΗ` στον editor για να τα δείτε με τη σειρά:

| Βήμα       | Τι γίνεται                                                     |
|------------|----------------------------------------------------------------|
| `[ΒΑΣΗ 1]` | Στοιχεία σύνδεσης: host `mysql`, χρήστης, κωδικός, βάση       |
| `[ΒΑΣΗ 2]` | Άνοιγμα σύνδεσης (`new mysqli(...)`)                           |
| `[ΒΑΣΗ 3]` | Κωδικοποίηση `utf8mb4`, για σωστά ελληνικά                    |
| `[ΒΑΣΗ 4]` | Απλό ερώτημα SQL (`SELECT COUNT(*)`)                           |
| `[ΒΑΣΗ 5]` | Prepared statement με `?` και `bind_param` (κατά SQL injection)|
| `[ΒΑΣΗ 6]` | Ανάκτηση των γραμμών σε πίνακα PHP (`fetch_all`)               |
| `[ΒΑΣΗ 7]` | Κλείσιμο της σύνδεσης                                          |
| `[ΒΑΣΗ 8]` | Χειρισμός σφαλμάτων (`try / catch`)                            |
| `[ΒΑΣΗ 9]` | Εμφάνιση των δεδομένων μέσα στο HTML                           |

Τα στοιχεία σύνδεσης της MySQL ορίζονται στο `env/mysql.env`:

```ini
MYSQL_ROOT_PASSWORD=123456
MYSQL_DATABASE=DockerDB
MYSQL_USER=duser
MYSQL_PASSWORD=123456
```

---

## Το εργαστήριο

Το `library.php` συνδέεται απευθείας στη MySQL. Στο εργαστήριο φτιάχνετε έναν δεύτερο δρόμο προς την ίδια βάση: ένα **REST API** σε Python με **FastAPI**. Στο τέλος η σελίδα `library-api.html` δείχνει τα ίδια βιβλία, αλλά παίρνει τα δεδομένα από το API σε μορφή JSON.

```mermaid
flowchart LR
    B["Browser"] -->|"http://localhost:8088/library-api.html"| N["nginx"]
    B -->|"fetch /api/books (JSON)"| N
    N -->|"/api/ (HTTP :8000)"| F["api (FastAPI)"]
    N -->|"αρχεία .php"| P["php-fpm"]
    F -->|"SQL (:3306)"| M[("mysql")]
    P -->|"SQL (:3306)"| M
```

### Τι υπάρχει ήδη

| Αρχείο | Τι κάνει |
|--------|----------|
| `api/Dockerfile` | Python 3.13 και οι βιβλιοθήκες, εκκίνηση με `fastapi dev` |
| `api/requirements.txt` | fastapi, sqlmodel, pymysql, cryptography |
| `api/app/main.py` | Η εφαρμογή FastAPI, χωρίς endpoints ακόμα |
| `docker-compose.yml` | Το service `api` στη θύρα 8001, με τον κωδικό της MySQL από το `env/mysql.env` |
| `src/library-api.html` | Η σελίδα που καλεί το API, με τα σχόλια `[SITE 1]` έως `[SITE 6]` |
| `src/covers.json` | Τα εξώφυλλα των βιβλίων (αριθμοί εξωφύλλων του Open Library) |

Μόλις ξεκινήσει το project, το http://localhost:8001/api/docs δείχνει την τεκμηρίωση του API, ακόμα χωρίς endpoints. Ο φάκελος `api/app` είναι volume, οπότε κάθε αποθήκευση φαίνεται αμέσως.

### Τι θα φτιάξετε

| Βήμα | Τι γράφετε |
|------|------------|
| 1 | Ένα πρώτο endpoint, `GET /api/hello` |
| 2 | `database.py` (σύνδεση με τη MySQL), `models.py` (η κλάση `Book`) και `GET /api/books/{id}` |
| 3 | `GET /api/books` με αναζήτηση, ταξινόμηση και σελιδοποίηση |
| 4 | `POST`, `PATCH`, `DELETE` και απάντηση `503` όταν η βάση δεν απαντά |
| 5 | Τον κανόνα `location /api/` στο `docker/nginx/default.conf`, ώστε η σελίδα να βρίσκει το API |
| 6 | Μια συλλογή Postman με αυτόματα tests |

Στο τέλος το http://localhost:8088/library-api.html δείχνει, προσθέτει και διαγράφει βιβλία μέσα από το API.

### Θύρες

Οι θύρες στον υπολογιστή είναι επιλεγμένες ώστε να μη συγκρούονται με προγράμματα που συχνά υπάρχουν ήδη σε έναν υπολογιστή ανάπτυξης, όπως XAMPP, IIS, Apache, τοπική MySQL ή άλλοι servers στη θύρα 8000:

| Service | Θύρα στον υπολογιστή | Θύρα στο container |
|---------|----------------------|--------------------|
| `nginx` | 8088 | 80 |
| `api` | 8001 | 8000 |
| `phpmyadmin` | 8085 | 80 |
| `mysql` | καμία, μόνο εσωτερικά | 3306 |

---

## Δομή του project

```
webserver/
├── docker-compose.yml        # ορισμός των 5 services
├── api/                      # το REST API (Dockerfile, requirements.txt, app/main.py)
├── bookstore.sql             # η βάση bookstore, φορτώνεται αυτόματα στο πρώτο ξεκίνημα
├── docker/
│   ├── nginx/
│   │   ├── Dockerfile        # image του nginx + ρυθμίσεις
│   │   └── default.conf      # προώθηση των .php στο php-fpm
│   └── php/
│       └── Dockerfile        # PHP 8.4 + επεκτάσεις mysqli, pdo_mysql
├── env/
│   └── mysql.env             # κωδικοί της MySQL
├── src/                      # οι σελίδες του site (→ /var/www/html)
│   ├── index.php             # phpinfo()
│   ├── mysql.php             # έλεγχος σύνδεσης (PDO)
│   ├── library.php           # λίστα βιβλίων (mysqli)
│   ├── library-api.html      # λίστα βιβλίων μέσω του API
│   ├── css/style.css         # κοινό στυλ των δύο σελίδων της βιβλιοθήκης
│   └── covers.json           # εξώφυλλα των βιβλίων
├── logs/nginx/               # access.log, error.log
└── database/mysql/           # δεδομένα MySQL (δημιουργείται αυτόματα)
```

Οι φάκελοι `src/`, `logs/nginx/` και `database/mysql/` συνδέονται με τα containers μέσω **volumes**. Κάθε αλλαγή σε αρχείο του `src/` φαίνεται αμέσως στον browser, χωρίς rebuild.

---

## Χρήσιμες εντολές

```bash
docker compose up -d --build   # δημιουργία images και εκκίνηση στο background
docker compose ps              # κατάσταση των containers
docker compose logs -f php     # logs ενός service (Ctrl+C για έξοδο)
docker compose exec mysql mysql -uroot -p123456   # κονσόλα MySQL
docker compose stop            # σταμάτημα (τα containers διατηρούνται)
docker compose down            # σταμάτημα και διαγραφή containers/δικτύου
```

---

> ⚠️ Οι κωδικοί σε αυτό το repository είναι **μόνο για εκπαιδευτική χρήση**. Μην χρησιμοποιείτε αυτή τη ρύθμιση σε server παραγωγής.
