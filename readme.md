# LibraCore 📚
A Library Management System REST API built with Flask and MySQL.

## Setup
1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Create a `db.py` file with your MySQL credentials:
```python
    import mysql.connector
    conn = mysql.connector.connect(
        host='localhost',
        user='your_username',
        password='your_password',
        database='libracore'
    )
    cursor = conn.cursor()
```
4. Run the SQL schema to create the database
5. Run the app: `python main.py`

## API Routes

### Books
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/book/search_book/<book_id>` | Get book by ID |
| POST | `/book/add_book` | Add a new book |
| POST | `/book/update_book` | Update book details |
| POST | `/book/delete_book` | Delete a book |

### Members
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/members/find_member_details/<member_id>` | Get member by ID |
| POST | `/members/register` | Register a new member |
| POST | `/members/update_member_details` | Update member details |
| POST | `/members/delete_member` | Delete a member |

### Transactions
| Method | Route | Description |
|--------|-------|-------------|
| POST | `/transactions/issue_book` | Issue a book |
| POST | `/transactions/return_book` | Return a book |
| GET | `/transactions/get_member_transaction/<member_id>` | Get all transactions |
| GET | `/transactions/get_active_borrows/<member_id>` | Get active borrows |

### Fee Records
| Method | Route | Description |
|--------|-------|-------------|
| GET | `/fee_records/get_fee_by_transaction/<txn_id>` | Get fee by transaction |
| GET | `/fee_records/get_unpaid_fees/<member_id>` | Get unpaid fees |
| POST | `/fee_records/pay_fee` | Pay a fee |