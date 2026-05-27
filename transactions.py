from db import cursor,conn
from datetime import date,datetime
import logging

class Transactions:

    def issue_book(self,member_id,book_id,due_date):

        try:

            if not member_id or  not book_id or not due_date:
                return False,"Please enter all the details"
            
            cursor.execute("Select * from books where book_id = %s",(book_id,))
            books = cursor.fetchone()
            if not books:
                return False,"Book doesnt exist"
            
            cursor.execute("Select * from members where member_id = %s",(member_id,))
            members = cursor.fetchone()
            if not members:
                return False,"Membership doesnt exist"
            
            if books[4] == 0:
                return False,"The book is not availabe"
            
            if members[3] == 3:
                return False,"You reached your maximum number of books to be borrowed"
            
            try:
                due_date = datetime.strptime(due_date,"%Y-%m-%d").date()
            except ValueError:
                return False,"Your date should be in YYYY-MM-DD format"
            today = date.today()
            if due_date < today:
                return False,"Due date is incorrect"
            
            cursor.execute("Select 1 from borrow_transactions where book_id = %s and member_id = %s and txn_status = 'issued'",(book_id,member_id))
            result = cursor.fetchone()
            if result:
                return False,"Same book is already issued"
            
            cursor.execute("Update books set available_copies = available_copies - 1 where book_id = %s",(book_id,))
            cursor.execute("Update members set borrow_count = borrow_count + 1 where member_id =%s",(member_id,))
            cursor.execute("Insert into borrow_transactions (book_id,member_id,due_date) values(%s,%s,%s)",(book_id,member_id,due_date))
            conn.commit()
            
            return True,"Book Issued successfully"
        
        except Exception as e:

            conn.rollback()
            logging.error(f"issue_book error:{e}")
            return False,"Some error occured!"
        
    def return_book(self,txn_id):
        try:
            if not txn_id:
                return False,"Transaction id not provided"
            
            cursor.execute("Select * from borrow_transactions where txn_id = %s and txn_status = 'issued'",(txn_id,))
            transaction = cursor.fetchone()
            if not transaction:
                return False,"Book was not issued"
            
            book_id = transaction[1]
            member_id = transaction[2]

            return_date = date.today()
            fine = 0
            if return_date > transaction[4]:
                days = (return_date - transaction[4]).days
                fine = days * 5
            
            cursor.execute("Update borrow_transactions set txn_status = 'returned',return_date = %s where txn_id = %s",(return_date,txn_id))
            cursor.execute("Update books set available_copies = available_copies + 1 where book_id = %s",(book_id,))
            cursor.execute("Update members set borrow_count = borrow_count - 1 where member_id = %s",(member_id,))

            if fine>0:
                cursor.execute("Insert into fee_records(txn_id,amount,paid_status) values(%s,%s,'paid')",(txn_id,fine))

            conn.commit()

            return True,"Book returned succesfully"
        
        except Exception as e:

            conn.rollback()
            logging.error(f"return_book error : {e}")
            return False,"Some error occurred"
        
    def get_member_transactions(self,member_id):
        try:
            if not member_id:
                return False,"Member id not provided"
            
            cursor.execute("Select 1 from members where member_id = %s",(member_id,))
            member=cursor.fetchone()
            if not member:
                return False,"Membership doesnt exist"
            
            cursor.execute("Select * from borrow_transactions where member_id = %s",(member_id,))
            result = cursor.fetchall()

            if not result:
                return True,"Transactions not found"

            return True,result
        
        except Exception as e:

            logging.error(f"get_member_transaction error:{e}")
            return False,"Some error occurred"

    def get_active_borrows(self,member_id):
        try:
            if not member_id:
                return False,"Member id not provided!"
            
            cursor.execute("Select 1 from members where member_id = %s",(member_id,))
            member = cursor.fetchone()
            if not member:
                return False,"Membership doesn't exist"
            
            cursor.execute("Select * from borrow_transactions where member_id = %s and txn_status = 'issued'",(member_id,))
            result = cursor.fetchall()

            if not result:
                return True,"No active borrows"
            
            return True,result
        
        except Exception as e:

            logging.error(f"Get_active_borrows error: {e}")
            return False,"Some error occurred"