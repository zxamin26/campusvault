from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def hasher(password: str):
    return password_hash.hash(password)

def verify_pass(plain_pass,hashed_pass):
    return password_hash.verify(plain_pass,hashed_pass)