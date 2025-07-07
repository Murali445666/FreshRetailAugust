from werkzeug.security import generate_password_hash
import getpass

# --- Script to generate a password hash ---

# Use getpass for a secure prompt that doesn't show the password as you type.
password = getpass.getpass("Enter the password to hash: ")

hashed_password = generate_password_hash(password)

print("\n--- HASH GENERATED ---")
print(f"Plain Text: {'*' * len(password)}")
print(f"Hashed Value: {hashed_password}")
print("\nCopy the hashed value above to use in your SQL script.")