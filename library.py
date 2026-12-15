"""PS 85: Console-based Library Management System."""

import os
from pathlib import Path
import tempfile

DATA_FILE = Path(__file__).with_name("library.txt")
VALID_STATUSES = {"available": "Available", "issued": "Issued"}


def load_books(filepath: Path = DATA_FILE) -> list[dict[str, str]]:
    """Load book records from the pipe-delimited data file."""
    books: list[dict[str, str]] = []
    try:
        with filepath.open("r", encoding="utf-8") as f:
            for line_num, raw_line in enumerate(f, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                parts = [part.strip() for part in line.split("|")]
                if len(parts) < 4:
                    print(f"Skipping malformed record on line {line_num}.")
                    continue
                raw_status = parts[3].lower()
                status = VALID_STATUSES.get(raw_status)
                if status is None:
                    print(
                        f"Skipping record {parts[0]} on line {line_num}: "
                        f"invalid status '{parts[3]}'."
                    )
                    continue
                member = parts[4] if len(parts) > 4 else ""
                if status == "Available":
                    member = ""
                books.append(
                    {
                        "id": parts[0],
                        "title": parts[1],
                        "author": parts[2],
                        "status": status,
                        "member": member,
                    }
                )
    except FileNotFoundError:
        pass
    return books


def save_books(books: list[dict[str, str]], filepath: Path = DATA_FILE) -> None:
    """Persist book records atomically using a temporary file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "|".join(
            [
                book["id"],
                book["title"],
                book["author"],
                book["status"],
                book.get("member", ""),
            ]
        )
        for book in books
    ]
    content = "\n".join(lines) + ("\n" if lines else "")

    fd, tmp_path = tempfile.mkstemp(dir=filepath.parent, prefix=".library_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
            tmp_file.write(content)
        os.replace(tmp_path, filepath)
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def next_book_id(books: list[dict[str, str]]) -> str:
    """Generate the next sequential book ID starting at B101."""
    max_num = 100
    for book in books:
        book_id = book.get("id", "").upper()
        if book_id.startswith("B") and book_id[1:].isdigit():
            max_num = max(max_num, int(book_id[1:]))
    return f"B{max_num + 1}"


def prompt_non_empty(prompt_text: str) -> str:
    """Prompt until the user provides a non-empty string without '|'."""
    while True:
        value = input(prompt_text).strip()
        if not value:
            print("Input cannot be empty. Please try again.")
            continue
        if "|" in value:
            print("Input cannot contain the '|' character. Please try again.")
            continue
        return value


def format_book(book: dict[str, str]) -> str:
    """Format a single book record for display."""
    status_display = book["status"]
    if book["status"] == "Issued" and book.get("member"):
        status_display = f"Issued to {book['member']}"
    return f"{book['id']} | {book['title']} | {book['author']} | {status_display}"


def available_count(books: list[dict[str, str]]) -> int:
    """Return the number of books currently available."""
    return sum(1 for book in books if book["status"] == "Available")


def find_book_by_id(books: list[dict[str, str]], book_id: str) -> dict[str, str] | None:
    """Find a book by ID (case-insensitive)."""
    target = book_id.strip().upper()
    for book in books:
        if book["id"].upper() == target:
            return book
    return None


def add_book(books: list[dict[str, str]], filepath: Path = DATA_FILE) -> None:
    """Add a new book and save immediately."""
    title = prompt_non_empty("Enter book title: ")
    author = prompt_non_empty("Enter author name: ")
    book = {
        "id": next_book_id(books),
        "title": title,
        "author": author,
        "status": "Available",
        "member": "",
    }
    books.append(book)
    save_books(books, filepath)
    print(f"Book added: {format_book(book)}")


def issue_book(books: list[dict[str, str]], filepath: Path = DATA_FILE) -> None:
    """Issue an available book to a member and save immediately."""
    book_id = input("Enter book ID to issue: ").strip()
    book = find_book_by_id(books, book_id)
    if book is None:
        print("Book not found.")
        return
    if book["status"] == "Issued":
        borrower = book.get("member") or "another member"
        print(f"Book '{book['title']}' is already issued to {borrower}.")
        return
    member = prompt_non_empty("Enter member name: ")
    book["status"] = "Issued"
    book["member"] = member
    save_books(books, filepath)
    print(f"Book '{book['title']}' issued to {member}.")
    print(f"Available books remaining: {available_count(books)}")


def return_book(books: list[dict[str, str]], filepath: Path = DATA_FILE) -> None:
    """Return an issued book and save immediately."""
    book_id = input("Enter book ID to return: ").strip()
    book = find_book_by_id(books, book_id)
    if book is None:
        print("Book not found.")
        return
    if book["status"] == "Available":
        print(f"Book '{book['title']}' is already marked as Available.")
        return
    book["status"] = "Available"
    book["member"] = ""
    save_books(books, filepath)
    print(f"Book '{book['title']}' returned successfully.")


def search_books(books: list[dict[str, str]]) -> None:
    """Search books by title or author (case-insensitive substring)."""
    query = input("Enter title or author to search: ").strip().lower()
    if not query:
        print("Search query cannot be empty.")
        return
    matches = [
        book
        for book in books
        if query in book["title"].lower() or query in book["author"].lower()
    ]
    if not matches:
        print("No matching books found.")
        return
    for book in matches:
        print(format_book(book))


def view_books(books: list[dict[str, str]]) -> None:
    """Display all books in the library."""
    if not books:
        print("No books in the library.")
        return
    for book in books:
        print(format_book(book))


def print_menu() -> None:
    """Print the main interactive menu."""
    print("\n--- Library Management System ---")
    print("1. Add book")
    print("2. Issue book")
    print("3. Return book")
    print("4. Search books")
    print("5. View all books")
    print("6. Exit")


def main() -> None:
    """Run the interactive library console loop."""
    books = load_books(DATA_FILE)
    try:
        while True:
            print_menu()
            choice = input("Choose an option (1-6): ").strip()
            if choice == "1":
                add_book(books, DATA_FILE)
            elif choice == "2":
                issue_book(books, DATA_FILE)
            elif choice == "3":
                return_book(books, DATA_FILE)
            elif choice == "4":
                search_books(books)
            elif choice == "5":
                view_books(books)
            elif choice == "6":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please enter a number from 1 to 6.")
    except (KeyboardInterrupt, EOFError):
        print("\nExiting safely...")
    finally:
        save_books(books, DATA_FILE)


if __name__ == "__main__":
    main()
