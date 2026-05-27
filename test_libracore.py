import pytest
import mysql.connector
from datetime import date, timedelta

# ── Test DB connection ──────────────────────────────────────────────────────
test_conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="hello123",
    database="libracore_test"
)
test_cursor = test_conn.cursor()

# Monkey-patch db module so all classes use the test DB
import db
db.conn = test_conn
db.cursor = test_cursor

from book import Book
from members import Member
from transactions import Transactions
from feeRecords import FeeRecords
from main import app

book = Book()
member = Member()
transaction = Transactions()
fee = FeeRecords()


# ── Helpers ─────────────────────────────────────────────────────────────────
def insert_test_book(title="Test Book", author="Test Author",
                     isbn="ISBN-TEST-001", copies=5):
    test_cursor.execute(
        "INSERT INTO books (title, author, isbn, available_copies, total_copies) "
        "VALUES (%s, %s, %s, %s, %s)",
        (title, author, isbn, copies, copies)
    )
    test_conn.commit()
    return test_cursor.lastrowid


def insert_test_member(name="Test User", email="testuser@gmail.com"):
    test_cursor.execute(
        "INSERT INTO members (name, email) VALUES (%s, %s)",
        (name, email)
    )
    test_conn.commit()
    return test_cursor.lastrowid


def insert_test_transaction(book_id, member_id, due_date=None):
    if due_date is None:
        due_date = date.today() + timedelta(days=7)
    test_cursor.execute(
        "INSERT INTO borrow_transactions (book_id, member_id, due_date) "
        "VALUES (%s, %s, %s)",
        (book_id, member_id, due_date)
    )
    test_cursor.execute(
        "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s",
        (book_id,)
    )
    test_cursor.execute(
        "UPDATE members SET borrow_count = borrow_count + 1 WHERE member_id = %s",
        (member_id,)
    )
    test_conn.commit()
    return test_cursor.lastrowid


def cleanup():
    test_cursor.execute("DELETE FROM fee_records")
    test_cursor.execute("DELETE FROM borrow_transactions")
    test_cursor.execute("DELETE FROM members")
    test_cursor.execute("DELETE FROM books")
    test_conn.commit()


# ── Fixtures ─────────────────────────────────────────────────────────────────
@pytest.fixture(autouse=True)
def run_cleanup():
    """Runs cleanup before and after every test automatically."""
    cleanup()
    yield
    cleanup()


@pytest.fixture
def flask_client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


# ════════════════════════════════════════════════════════════════════════════
# BOOK TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestBook:

    def test_add_book_success(self):
        success, msg = book.add_book("Clean Code", "Robert Martin", "ISBN-001", 3)
        assert success is True
        assert msg == "Book inserted successfully!"

    def test_add_book_duplicate_isbn(self):
        book.add_book("Clean Code", "Robert Martin", "ISBN-001", 3)
        success, msg = book.add_book("Another Book", "Someone", "ISBN-001", 2)
        assert success is False
        assert "already exists" in msg.lower()

    def test_add_book_missing_fields(self):
        success, msg = book.add_book("", "Author", "ISBN-002", 3)
        assert success is False

    def test_add_book_zero_copies(self):
        success, msg = book.add_book("Book", "Author", "ISBN-003", 0)
        assert success is False
        assert "greater than 0" in msg.lower()

    def test_find_book_by_id_success(self):
        book_id = insert_test_book()
        success, result = book.search_book(book_id)
        assert success is True
        assert result[0] == book_id

    def test_find_book_by_id_not_found(self):
        success, msg = book.search_book(99999)
        assert success is False

    def test_update_book_success(self):
        book_id = insert_test_book()
        success, msg = book.update_book(book_id, title="Updated Title")
        assert success is True

    def test_update_book_reduce_below_borrowed(self):
        book_id = insert_test_book(copies=5)
        member_id = insert_test_member()
        insert_test_transaction(book_id, member_id)
        # 1 copy borrowed, try to reduce total to 0
        success, msg = book.update_book(book_id, total_copies=0)
        assert success is False
        assert "borrowed" in msg.lower()

    def test_delete_book_success(self):
        book_id = insert_test_book()
        success, msg = book.delete_book(str(book_id))
        assert success is True

    def test_delete_book_with_active_issue(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        insert_test_transaction(book_id, member_id)
        success, msg = book.delete_book(str(book_id))
        assert success is False
        assert "issued" in msg.lower()

    def test_delete_book_not_found(self):
        success, msg = book.delete_book("99999")
        assert success is False


# ════════════════════════════════════════════════════════════════════════════
# MEMBER TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestMember:

    def test_register_success(self):
        success, msg = member.register("Alice", "alice@gmail.com")
        assert success is True
        assert msg == "Registered Successfully"

    def test_register_duplicate_email(self):
        member.register("Alice", "alice@gmail.com")
        success, msg = member.register("Bob", "alice@gmail.com")
        assert success is False
        assert "duplicate" in msg.lower()

    def test_register_invalid_email(self):
        success, msg = member.register("Alice", "alice@yahoo.com")
        assert success is False

    def test_register_missing_fields(self):
        success, msg = member.register("", "alice@gmail.com")
        assert success is False

    def test_find_member_success(self):
        member_id = insert_test_member()
        success, result = member.find_member(member_id)
        assert success is True
        assert result[0] == member_id

    def test_find_member_not_found(self):
        success, msg = member.find_member(99999)
        assert success is False

    def test_update_member_success(self):
        member_id = insert_test_member()
        success, msg = member.update_member(member_id, name="Updated Name")
        assert success is True

    def test_update_member_duplicate_email(self):
        id1 = insert_test_member(name="User1", email="user1@gmail.com")
        id2 = insert_test_member(name="User2", email="user2@gmail.com")
        success, msg = member.update_member(id2, email="user1@gmail.com")
        assert success is False
        assert "exists" in msg.lower()

    def test_delete_member_success(self):
        member_id = insert_test_member()
        success, msg = member.delete_member(member_id)
        assert success is True

    def test_delete_member_with_active_borrow(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        insert_test_transaction(book_id, member_id)
        success, msg = member.delete_member(member_id)
        assert success is False
        assert "borrowed" in msg.lower()


# ════════════════════════════════════════════════════════════════════════════
# TRANSACTION TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestTransactions:

    def test_issue_book_success(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        due_date = str(date.today() + timedelta(days=7))
        success, msg = transaction.issue_book(member_id, book_id, due_date)
        assert success is True
        assert msg == "Book Issued successfully"

    def test_issue_book_not_available(self):
        book_id = insert_test_book(copies=1)
        member_id = insert_test_member()
        insert_test_transaction(book_id, member_id)
        member_id2 = insert_test_member(name="User2", email="user2@gmail.com")
        due_date = str(date.today() + timedelta(days=7))
        success, msg = transaction.issue_book(member_id2, book_id, due_date)
        assert success is False
        assert "available" in msg.lower()

    def test_issue_book_max_borrow_limit(self):
        member_id = insert_test_member()
        for i in range(3):
            b_id = insert_test_book(isbn=f"ISBN-LIM-{i}")
            insert_test_transaction(b_id, member_id)
        new_book_id = insert_test_book(isbn="ISBN-LIM-NEW")
        due_date = str(date.today() + timedelta(days=7))
        success, msg = transaction.issue_book(member_id, new_book_id, due_date)
        assert success is False
        assert "maximum" in msg.lower()

    def test_issue_book_past_due_date(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        past_date = str(date.today() - timedelta(days=1))
        success, msg = transaction.issue_book(member_id, book_id, past_date)
        assert success is False
        assert "date" in msg.lower()

    def test_issue_same_book_twice(self):
        book_id = insert_test_book(copies=5)
        member_id = insert_test_member()
        due_date = str(date.today() + timedelta(days=7))
        transaction.issue_book(member_id, book_id, due_date)
        success, msg = transaction.issue_book(member_id, book_id, due_date)
        assert success is False
        assert "already issued" in msg.lower()

    def test_return_book_success(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        txn_id = insert_test_transaction(book_id, member_id)
        success, msg = transaction.return_book(txn_id)
        assert success is True

    def test_return_book_already_returned(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        txn_id = insert_test_transaction(book_id, member_id)
        transaction.return_book(txn_id)
        success, msg = transaction.return_book(txn_id)
        assert success is False

    def test_return_book_overdue_creates_fee(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        past_due = date.today() - timedelta(days=3)
        txn_id = insert_test_transaction(book_id, member_id, due_date=past_due)
        transaction.return_book(txn_id)
        test_cursor.execute(
            "SELECT amount FROM fee_records WHERE txn_id = %s", (txn_id,)
        )
        fee_row = test_cursor.fetchone()
        assert fee_row is not None
        assert fee_row[0] == 15  # 3 days * ₹5

    def test_get_member_transactions(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        insert_test_transaction(book_id, member_id)
        success, result = transaction.get_member_transactions(member_id)
        assert success is True
        assert len(result) >= 1

    def test_get_active_borrows(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        insert_test_transaction(book_id, member_id)
        success, result = transaction.get_active_borrows(member_id)
        assert success is True
        assert len(result) >= 1


# ════════════════════════════════════════════════════════════════════════════
# FEE RECORD TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestFeeRecords:

    def _create_overdue_txn(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        past_due = date.today() - timedelta(days=3)
        txn_id = insert_test_transaction(book_id, member_id, due_date=past_due)
        transaction.return_book(txn_id)
        test_cursor.execute(
            "SELECT fee_id FROM fee_records WHERE txn_id = %s", (txn_id,)
        )
        fee_row = test_cursor.fetchone()
        return txn_id, fee_row[0], member_id

    def test_get_fee_by_transaction_success(self):
        txn_id, fee_id, _ = self._create_overdue_txn()
        success, result = fee.get_fee_by_transaction(txn_id)
        assert success is True

    def test_get_fee_by_transaction_no_fee(self):
        book_id = insert_test_book()
        member_id = insert_test_member()
        txn_id = insert_test_transaction(book_id, member_id)
        transaction.return_book(txn_id)
        success, msg = fee.get_fee_by_transaction(txn_id)
        assert success is False
        assert "no fee" in msg.lower()

    def test_get_unpaid_fees_success(self):
        txn_id, fee_id, member_id = self._create_overdue_txn()
        success, result = fee.get_unpaid_fees(member_id)
        assert success is True

    def test_pay_fee_success(self):
        txn_id, fee_id, _ = self._create_overdue_txn()
        success, msg = fee.pay_fee(fee_id)
        assert success is True

    def test_pay_fee_already_paid(self):
        txn_id, fee_id, _ = self._create_overdue_txn()
        fee.pay_fee(fee_id)
        success, msg = fee.pay_fee(fee_id)
        assert success is False
        assert "already paid" in msg.lower()


# ════════════════════════════════════════════════════════════════════════════
# FLASK ROUTE TESTS
# ════════════════════════════════════════════════════════════════════════════

class TestFlaskRoutes:

    def test_add_book_route(self, flask_client):
        res = flask_client.post("/book/add_book", json={
            "title": "Flask Book",
            "author": "Author",
            "isbn": "ISBN-FLASK-001",
            "total_copies": 3
        })
        data = res.get_json()
        assert data["success"] is True

    def test_search_book_route(self, flask_client):
        book_id = insert_test_book()
        res = flask_client.get(f"/book/search_book/{book_id}")
        data = res.get_json()
        assert data["success"] is True

    def test_register_member_route(self, flask_client):
        res = flask_client.post("/members/register", json={
            "name": "Flask User",
            "email": "flaskuser@gmail.com"
        })
        data = res.get_json()
        assert data["success"] is True

    def test_issue_book_route(self, flask_client):
        book_id = insert_test_book()
        member_id = insert_test_member()
        res = flask_client.post("/transactions/issue_book", json={
            "book_id": book_id,
            "member_id": member_id,
            "due_date": str(date.today() + timedelta(days=7))
        })
        data = res.get_json()
        assert data["success"] is True

    def test_return_book_route(self, flask_client):
        book_id = insert_test_book()
        member_id = insert_test_member()
        txn_id = insert_test_transaction(book_id, member_id)
        res = flask_client.post("/transactions/return_book", json={
            "txn_id": txn_id
        })
        data = res.get_json()
        assert data["success"] is True

    def test_pay_fee_route(self, flask_client):
        book_id = insert_test_book()
        member_id = insert_test_member()
        past_due = date.today() - timedelta(days=3)
        txn_id = insert_test_transaction(book_id, member_id, due_date=past_due)
        transaction.return_book(txn_id)
        test_cursor.execute(
            "SELECT fee_id FROM fee_records WHERE txn_id = %s", (txn_id,)
        )
        fee_row = test_cursor.fetchone()
        res = flask_client.post("/fee_records/pay_fee", json={
            "fee_id": fee_row[0]
        })
        data = res.get_json()
        assert data["success"] is True
