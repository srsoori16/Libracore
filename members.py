from db import cursor,conn
import logging
class Member:
    def register(self,name,email):

        try:

            if not name or not name.strip() or not email or not email.strip():
                return False,'Please enter your name and email'
            
            name = name.strip()
            email = email.strip().lower()

            if not email.endswith("@gmail.com"):
                return False,"Email is incorrect"
            
            cursor.execute("Select email from members where email = %s",(email,))
            emails = cursor.fetchone()

            if emails:
                return False,"Duplicate email"
            
            cursor.execute("Insert into members(name,email) values(%s,%s)",(name,email))
            conn.commit()

            return True,"Registered Successfully"
        
        except Exception as e:
            conn.rollback()
            logging.error(f"register_error:{e}")
            return False,"Some error occured"
        
    def find_member(self,member_id):

        try:

            if not member_id:
                return False,"Enter ur member id"
            
            cursor.execute("Select * from members where member_id = %s",(member_id,))
            result = cursor.fetchone()

            if not result:
                return False,"Member not exist"
            
            return True,result
        
        except Exception as e:
            conn.rollback()
            logging.error(f"find_member_error: {e}")
            return False,"Some error occured!"
        
    def update_member(self,member_id,name=None,email=None):

        try:

            if not member_id :
                return False,"Member id not provided"
            
            if not name and not email:
                return False,"No feilds provided"
            
            cursor.execute("Select * from members where member_id = %s",(member_id,))
            result = cursor.fetchone()
            if not result:
                return False,"Member doesnt exist"
            if name:
                if not name.strip():
                    return False,"Name is empty"
                else:
                    name = name.strip()
            if email:
                if not email.strip():
                    return False,"Email is empty"
                else:
                    email = email.strip().lower()
            if email:
                cursor.execute("Select email from members where member_id != %s and email = %s",(member_id,email))
                emails = cursor.fetchone()
                if emails:
                    return False,"The email u provided already exixts"
                
            new_name = name if name else result[1]
            new_email = email if email else result[2]

            cursor.execute("Update members set name = %s ,email=%s where member_id = %s",(new_name,new_email,member_id))
            conn.commit()

            return True,"Member details updated successfully"
        
        except Exception as e:
            conn.rollback()
            logging.error(f"update_member error:{e}")
            return False,"Some error Occured"
        
    def delete_member(self,member_id):

        try:

            if not member_id:
                return False,"Member id not provided"
            
            cursor.execute("Select * from members where member_id = %s",(member_id,))
            result = cursor.fetchone()

            if not result:
                return False,"Member doesnt exist"
            
            if result[3] != 0:
                return False,"Member has borrowed books"
            
            cursor.execute("Delete from members where member_id=%s",(member_id,))
            conn.commit()

            return True,"member deleted successfully"
        
        except Exception as e:

            conn.rollback()

            logging.error(f"Delete_member error: {e}")
            return False,"Some error occured"