from db import cursor,conn
import logging

class Book:
    
    def search_book(self,book_id):

        try:

            if not book_id:
                return False,"Book id not provided"
            
            cursor.execute("select * from books where book_id = %s",(book_id,))
            result = cursor.fetchone()

            if not result:
                return False,"Book doesnt exist"
            
            return True,result
        
        except Exception as e:

            logging.error(f"Search_book error : {e}")
            return False,"Some error occured"

    # def find_book_by_title(self,title):
    #     try: 
    #         if not title or not title.strip():
    #             return False,"Books title not provided"
            
    #         search_term = f"%{title.strip()}%"

    #         cursor.execute("select book_id,title,author,available_copies from books where lower(title) like lower(%s)",
    #                     (search_term,))
            
    #         result = cursor.fetchall()

    #         if not result:
    #             return False,f"{title} doesnt exist"
            
    #         return True,result
    #     except Exception as e:
    #         logging.error(f"find_book error : {e}")
    #         return False,"some error occured"

    # def find_book_by_author(self,author):
    #     try:
    #         if not author or not author.strip():
    #             return False,f"Author name not provided"
            
    #         search_term = f"%{author.strip()}%"

    #         cursor.execute("select book_id,title,author,available_copies from books where lower(author) like lower(%s)"
    #                     ,(search_term,))
    #         result = cursor.fetchall()

    #         if not result:
    #             return False,f"{author} doesnt exist"
            
    #         return True,result
    #     except Exception as e:
    #         logging.error(f"find_book error : {e}")
    #         return False,"Some error occured!"
    
    def add_book(self,title,author,isbn,total_copies):
        try:
            if not title or not author or not isbn or total_copies is None:
                return False, "Please provide all the details"
            if not isinstance(title, str) or not isinstance(author, str) or not isinstance(isbn, str):
                return False, "Title, author, and ISBN must be strings"
            title, author, isbn = title.strip(), author.strip(), isbn.strip()
            if not title or not author or not isbn:
                return False, "Fields cannot be blank"

            try:
                total_copies = int(total_copies)
            except (ValueError, TypeError):
                return False, "total_copies must be a valid integer"

            if total_copies <= 0:
                return False, "Copies must be greater than 0"

            cursor.execute("SELECT isbn FROM books WHERE isbn = %s", (isbn,))
            if cursor.fetchone():
                return False, "ISBN already exists"

            cursor.execute(
                "INSERT INTO books (title, author, isbn, available_copies, total_copies) VALUES (%s, %s, %s, %s, %s)",
                (title, author, isbn, total_copies, total_copies)
            )
            conn.commit()
            return True, "Book inserted successfully!"
        except Exception as e:
            logging.error(f"add_book error: {e}")
            conn.rollback()
            return False, "Some unexpected error occurred"

    
    def update_book(self,book_id,title = None,author = None,isbn = None,total_copies = None):
        try:
            if not book_id:
                return False,"Book_id not provided"
            
            cursor.execute("Select * from books where book_id = %s",(book_id,))
            result = cursor.fetchone()
            if not result:
                return False,"Book doesnt exist"
            
            new_title = title.strip() if title else result[1]
            new_author = author.strip() if author else result[2]
            new_isbn = isbn.strip() if isbn else result[3]
            new_total_copies = int(total_copies) if total_copies is not None else result[5]
            if total_copies:
                currently_borrowed = result[5] - result[4]
                if currently_borrowed > new_total_copies:
                    return False,"Cant reduce below borrowed count"
                if total_copies>result[5]:
                    new_available = result[4] + (int(total_copies) - result[5])
                elif result[5] > total_copies: 
                    new_available = result[4] - (result[5]-int(total_copies)) 
                else:
                    new_available = result[4]
            else:
                new_available = result[4]

            cursor.execute("update books set title = %s,author=%s,isbn=%s,available_copies = %s,total_copies = %s where book_id = %s",
                        (new_title,new_author,new_isbn,new_available,new_total_copies,book_id))
            conn.commit()
            return True,"Book details updated successfully!"
        except Exception as e:
            conn.rollback()
            logging.error(f"update_book error : {e}")
            return False,"some error occured"


    def delete_book(self,book_id):
        try:
            if not book_id:
                return False,"book_id not provided"
            
            book_id = book_id.strip()
            cursor.execute("Select * from books where book_id = %s",(book_id,))
            result = cursor.fetchone()

            if not result:
                return False,f"{book_id} doesnt exist"
            if result[4] != result[5]:
                return False,"The book is still issued"
            cursor.execute("Delete from books where book_id=%s",(book_id,))
            conn.commit()
            return True,"Book deleted Successfully!"
        except Exception as e:
            conn.rollback()
            logging.error(f"delete_book error : {e}")
            return False,"some error occured"