

import re
import secrets
import string
import textwrap

def format_sms_message(message:str, width=35) -> str:
    """
    Automatically inserts \n into message for readability.
    suitable for both mobile screens and feature phones
    """
    return "\n".join(textwrap.wrap(text=message, width=width,
                                   break_long_words=False))


def generate_internal_username(email:str) -> str:
    # 1. Take the part before the '@'
    name_part = email.split('@')[0]
    
    # 2. Clean it: Remove anything that isn't a letter or number (links, symbols, etc.)
    clean_name = re.sub(r'[^a-zA-Z0-9]', '', name_part)
    
    # 3. Add a small random suffix to prevent collisions 
    # ('ghekf' becomes 'ghekf_a82j')
    suffix = ''.join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(4))
    
    return f"{clean_name}_{suffix}"


def generate_secure_password(length=14) -> str:
    """
    Generates a password that satisfies standard Django validators:
    - Minimum length
    - Not purely numeric
    - Includes variety to avoid 'CommonPassword' matches
    """
    if length < 12:
        length = 12  # Force enterprise minimum

    # Define character sets
    letters = string.ascii_letters
    digits = string.digits
    symbols = "!@#$%^&*()-_=+"
    
    # 1. Ensure we have at least one of each to avoid NumericPasswordValidator
    # and improve complexity against CommonPasswordValidator
    password = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(digits),
        secrets.choice(symbols),
    ]

    # 2. Fill the rest of the length with a mix of all characters
    all_characters = letters + digits + symbols
    password += [secrets.choice(all_characters) for _ in range(length - 4)]

    # 3. Shuffle the list so the required characters aren't always at the start
    secrets.SystemRandom().shuffle(password)
    
    return str("".join(password))