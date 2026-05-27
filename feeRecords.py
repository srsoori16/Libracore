from db import cursor,conn
import logging

class FeeRecords:

    def get_fee_by_transaction(self,txn_id):

        try:

            if not txn_id:
                return False,"Transaction_id not provided"
            
            cursor.execute("Select * from borrow_transactions where txn_id = %s",(txn_id,))
            result = cursor.fetchone()
            if not result:
                return False,"transaction doest exist"
            
            cursor.execute("Select * from fee_records where txn_id = %s",(txn_id,))
            transaction = cursor.fetchone()
            
            if not transaction:
                return False,"No fees was due"
            
            return True,transaction
        
        except Exception as e:
            logging.error(f"get_fee_by_transaction error:{e}")
            return False,"Some error occured"
    
    def get_unpaid_fees(self,member_id):

        try:

            if not member_id:
                return False,"Member id not provided"
            
            cursor.execute("Select 1 from members where member_id = %s",(member_id,))
            member = cursor.fetchone()
            if not member:
                return False,"Membership doesn't exist"
            
            cursor.execute("Select b.member_id,f.amount,f.paid_status from fee_records as f inner join borrow_transactions as b on f.txn_id = b.txn_id where b.member_id = %s and f.paid_status = 'unpaid'",(member_id,))

            result = cursor.fetchall()

            if not result:
                return True,"No Unpaid fees found"
            
            return True,result
        
        except Exception as e:

            logging.error(f"get_unpaid_fees error : {e}")
            return False,"Some error occurred"
        
    def pay_fee(self,fee_id):

        try:

            if not fee_id:
                return False,"Fee id not provided"
            
            cursor.execute("Select * from fee_records where fee_id = %s and paid_status = 'unpaid'",(fee_id,))
            result = cursor.fetchone()

            if not result:
                return False,"Fees already paid"
            
            cursor.execute("Update fee_records set paid_status = 'paid' where fee_id = %s",(fee_id,))
            conn.commit()

            return True,"Feed paid successfully"

        except Exception as e:

            conn.rollback()
            logging.error(f"Pay_fee error:{e}")
            return False,"Some error occurred"