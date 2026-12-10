
from getpass import getpass

from werkzeug.security import generate_password_hash
from mysql.connector import IntegrityError

from config import get_db_connection


def create_admin():

    print("\nCreate Admin Account")
    print("--------------------")

    email = input("Enter admin email: ").strip()
    password = getpass("Enter admin password: ")

    if not email or not password:
        print("Email and password are required.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Convert password into a secure hash
        password_hash = generate_password_hash(password)

        # Insert Admin account into users table
        query = """
            INSERT INTO users (
                email,
                password_hash,
                role,
                student_id
            )
            VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (email, password_hash, "admin", None)
        )

        connection.commit()

        print("\nAdmin account created successfully!")

    except IntegrityError:
        if connection:
            connection.rollback()

        print("\nThis email is already registered.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("\nError creating Admin account:", error)

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


if __name__ == "__main__":
    create_admin()
