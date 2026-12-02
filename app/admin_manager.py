from getpass import getpass
from app import models, passhash
from app.database import SessionLocal


def main():
    email = input("Admin email: ").strip()
    name = input("Admin name: ").strip()
    password = getpass("Password: ")

    db = SessionLocal()
    try:
        if db.query(models.Admin).filter(models.Admin.email == email).first():
            print("That email already exists.")
            return
        new_admin = models.Admin(email=email, name=name, password=passhash.hasher(password))
        db.add(new_admin)
        db.commit()
        print(f"Created admin id={new_admin.id}")
    finally:
        db.close()


if __name__ == "__main__":
    main()