from flask import Flask,request,jsonify
from book import Book
from members import Member
from transactions import Transactions
from feeRecords import FeeRecords

book = Book()
member = Member()
transaction = Transactions()
feeRec = FeeRecords()

app = Flask(__name__)

def configure_routes(app):

    @app.route("/book/search_book/<int:book_id>",methods=["GET"])
    def search_book(book_id):
        success,message = book.search_book(book_id)
        return jsonify({"success":success,"message":message})

    @app.route("/book/add_book",methods =["POST"])
    def add_book():
        data = request.get_json()
        title = data.get("title")
        author = data.get("author")
        isbn = data.get("isbn")
        total_copies = data.get("total_copies")
        success , message = book.add_book(title,author,isbn,total_copies)
        return jsonify({"success":success,"message":message})

    @app.route("/book/update_book",methods =["POST"])
    def update_book():
        data = request.get_json()
        book_id = data.get("book_id")
        title = data.get("title")
        author = data.get("author")
        isbn = data.get("isbn")
        total_copies = data.get("total_copies")
        success,message = book.update_book(book_id,title,author,isbn,total_copies)
        return jsonify({"success":success,"message":message})
    
    @app.route("/book/delete_book",methods =["POST"])
    def delete_book():
        data = request.get_json()
        book_id = data.get("book_id")
        success,message = book.delete_book(book_id)
        return jsonify({"success" : success,"message":message})
    
    @app.route("/members/register",methods=["POST"])
    def register():
        data = request.get_json()
        name = data.get("name")
        email = data.get("email")
        success,message = member.register(name,email)
        return jsonify({"success":success,"message":message})
    
    @app.route("/members/find_member_details/<int:member_id>",methods=["GET"])
    def find_member_details(member_id):
        success,message = member.find_member(member_id)
        return jsonify({"success":success,"message":message})
    
    @app.route("/members/update_member_details",methods = ["POST"])
    def update_member_details():
        data = request.get_json()
        member_id = data.get("member_id")
        name = data.get("name")
        email = data.get("email")
        success,message = member.update_member(member_id,name,email)
        return jsonify({"success":success,"message":message})
    
    @app.route("/members/delete_member",methods = ["POST"])
    def delete_member():
        data = request.get_json()
        member_id = data.get("member_id")
        success,message = member.delete_member(member_id)
        return jsonify({"success":success,"message":message})
    
    @app.route("/transactions/issue_book",methods = ["POST"])
    def issue_book():
        data = request.get_json()
        member_id = data.get("member_id")
        book_id = data.get("book_id")
        due_date = data.get("due_date")
        success,message = transaction.issue_book(member_id,book_id,due_date)
        return jsonify({"success":success,"message":message})
    
    @app.route("/transactions/return_book",methods=["POST"])
    def return_book():
        data = request.get_json()
        txn_id = data.get("txn_id")
        success,message = transaction.return_book(txn_id)
        return jsonify({"success":success,"message":message})
    
    @app.route("/transactions/get_member_transaction/<int:member_id>",methods=["GET"])
    def get_member_transaction(member_id):
        success,message = transaction.get_member_transactions(member_id)
        return jsonify({"success":success,"message":message})
    
    @app.route("/transactions/get_active_borrows/<int:member_id>",methods=["GET"])
    def get_active_borrows(member_id):
        success,message = transaction.get_active_borrows(member_id)
        return jsonify({"success":success,"message":message})
    
    @app.route("/fee_records/get_fee_by_transaction/<int:txn_id>",methods=["GET"])
    def get_fee_by_transaction(txn_id):
        success,message = feeRec.get_fee_by_transaction(txn_id)
        return jsonify({"success":success,"message":message})
    
    @app.route("/fee_records/get_unpaid_fees/<int:mem_id>",methods=["GET"])
    def get_unpaid_fees(mem_id):
        success,message = feeRec.get_unpaid_fees(mem_id)
        return jsonify({"success":success,"message":message})
    
    @app.route("/fee_records/pay_fee",methods=["POST"])
    def pay_fee():
        data = request.get_json()
        fee_id = data.get("fee_id")
        success,message = feeRec.pay_fee(fee_id)
        return jsonify({"success":success,"message":message})
    
configure_routes(app)

if __name__ == "__main__":
    app.run(debug=True)