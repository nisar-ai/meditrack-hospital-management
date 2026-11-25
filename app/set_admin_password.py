
import getpass
from werkzeug.security import generate_password_hash
from db import get_connection


def main():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        print("\n===== MEDTRACK ADMIN PASSWORD SETUP =====")

        cursor.execute("""
            SELECT user_id, username, full_name
            FROM users
            WHERE UPPER(role) = 'ADMIN'
              AND is_active = 'Y'
            ORDER BY user_id
        """)

        admins = cursor.fetchall()

        if not admins:
            print("No active ADMIN account was found.")
            print("Please check your USERS table.")
            return

        print("\nAvailable administrator accounts:\n")

        for admin in admins:
            print(
                f"ID: {admin[0]} | "
                f"Username: {admin[1]} | "
                f"Name: {admin[2]}"
            )

        username = input("\nEnter administrator username: ").strip()

        cursor.execute("""
            SELECT user_id
            FROM users
            WHERE UPPER(username) = UPPER(:username)
              AND UPPER(role) = 'ADMIN'
              AND is_active = 'Y'
        """, {"username": username})

        admin = cursor.fetchone()

        if not admin:
            print("Invalid administrator username.")
            return

        password = getpass.getpass("Enter new password: ")
        confirm_password = getpass.getpass("Confirm new password: ")

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        password_hash = generate_password_hash(password)

        cursor.execute("""
            UPDATE users
            SET password_hash = :password_hash
            WHERE user_id = :user_id
        """, {
            "password_hash": password_hash,
            "user_id": admin[0]
        })

        connection.commit()

        print("\nAdmin password updated successfully.")
        print("You can now log in to MediTrack.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("Password setup error:", error)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    main()
