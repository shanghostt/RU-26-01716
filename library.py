"""Library Management System — console app (PS 85)."""

FILENAME = "library.txt"
STARTING_ID = 101


def load_books():
    books = []
    try:
        with open(FILENAME, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                parts = line.split("|")
                if len(parts) < 4:
                    continue
                books.append(
                    {
                        "id": parts[0],
                        "title": parts[1],
                        "author": parts[2],
                        "status": parts[3],
                        "member": parts[4] if len(parts) > 4 else "",
                    }
                )
    except FileNotFoundError:
        pass
    return books


def save_books(books):
    with open(FILENAME, "w", encoding="utf-8") as file:
        for book in books:
            file.write(
                f"{book['id']}|{book['title']}|{book['author']}|"
                f"{book['status']}|{book.get('member', '')}\n"
            )


def next_book_id(books):
    if not books:
        return f"B{STARTING_ID}"
    numbers = []
    for book in books:
        book_id = book["id"]
        if book_id.startswith("B") and book_id[1:].isdigit():
            numbers.append(int(book_id[1:]))
    next_number = max(numbers) + 1 if numbers else STARTING_ID
    return f"B{next_number}"


def format_book(book):
    return f"{book['id']} | {book['title']} | {book['author']} | {book['status']}"


def find_book(books, book_id):
    for book in books:
        if book["id"].upper() == book_id.upper():
            return book
    return None


def available_count(books):
    return sum(1 for book in books if book["status"] == "Available")


def add_book(books):
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    if not title or not author:
        print("Title and author are required.")
        return

    book = {
        "id": next_book_id(books),
        "title": title,
        "author": author,
        "status": "Available",
        "member": "",
    }
    books.append(book)
    print(f"Book added. ID: {format_book(book)}")


def issue_book(books):
    book_id = input("Book ID: ").strip()
    book = find_book(books, book_id)
    if book is None:
        print(f"Book ID {book_id} not found.")
        return
    if book["status"] == "Issued":
        print(f"Book {book['id']} is already issued. Cannot issue again.")
        return

    member = input("Member: ").strip()
    if not member:
        print("Member name is required.")
        return

    book["status"] = "Issued"
    book["member"] = member
    print(f"Book {book['id']} issued to {member}. Status: Issued")
    print(f"Available books: {available_count(books)}")


def return_book(books):
    book_id = input("Book ID: ").strip()
    book = find_book(books, book_id)
    if book is None:
        print(f"Book ID {book_id} not found.")
        return
    if book["status"] == "Available":
        print(f"Book {book['id']} is already available.")
        return

    book["status"] = "Available"
    book["member"] = ""
    print(f"Book {book['id']} returned. Status: Available")


def search_books(books):
    print("1. Search by title")
    print("2. Search by author")
    choice = input("Choose search type: ").strip()
    if choice == "1":
        field = "title"
        term = input("Title: ").strip().lower()
    elif choice == "2":
        field = "author"
        term = input("Author: ").strip().lower()
    else:
        print("Invalid search option.")
        return

    if not term:
        print("Search term is required.")
        return

    matches = [book for book in books if term in book[field].lower()]
    if not matches:
        print("No matching books found.")
        return
    for book in matches:
        print(format_book(book))


def display_all(books):
    if not books:
        print("No books in the library.")
        return
    for book in books:
        print(format_book(book))


def show_menu():
    print("\n===== Library Management System =====")
    print("1. Add book")
    print("2. Issue book")
    print("3. Return book")
    print("4. Search books")
    print("5. View all books")
    print("6. Exit")


def main():
    books = load_books()
    while True:
        show_menu()
        choice = input("Enter option: ").strip()
        if choice == "1":
            add_book(books)
        elif choice == "2":
            issue_book(books)
        elif choice == "3":
            return_book(books)
        elif choice == "4":
            search_books(books)
        elif choice == "5":
            display_all(books)
        elif choice == "6":
            save_books(books)
            print("Data saved to library.txt. Goodbye.")
            break
        else:
            print("Invalid option. Please choose 1-6.")


if __name__ == "__main__":
    main()
