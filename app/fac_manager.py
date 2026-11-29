from getpass import getpass
from app import models, passhash
from app.database import SessionLocal


def main():
    email = input("Faculty email: ").strip()
    name = input("Faculty name: ").strip()
    password = getpass("Password: ")

    db = SessionLocal()
    try:
        if db.query(models.Faculty).filter(models.Faculty.email == email).first():
            print("That email already exists.")
            return
        fac = models.Faculty(email=email, name=name, password=passhash.hasher(password))
        db.add(fac)
        db.commit()
        print(f"Created faculty id={fac.id}")
    finally:
        db.close()


if __name__ == "__main__":
    main()