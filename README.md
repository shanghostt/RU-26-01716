# Library Management System

Console app to add, issue, return, search, and list books. Data is stored in `library.txt`. The first book ID is **B101**.

## Run

```bash
python library.py
```

## Menu

1. Add book
2. Issue book
3. Return book
4. Search books (by title or author)
5. View all books
6. Exit (saves to `library.txt`)

Already-issued books cannot be issued again. Books load from `library.txt` at start and are saved on exit.
