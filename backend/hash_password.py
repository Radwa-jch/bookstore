from werkzeug.security import generate_password_hash


hashed = generate_password_hash("101010")
print(hashed)

from werkzeug.security import generate_password_hash


hashed = generate_password_hash("202020")
print(hashed)
