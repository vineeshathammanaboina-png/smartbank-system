"""Print a password hash to use as ADMIN_PASSWORD_HASH."""
from getpass import getpass

from werkzeug.security import generate_password_hash

print(generate_password_hash(getpass("New admin password: ")))
