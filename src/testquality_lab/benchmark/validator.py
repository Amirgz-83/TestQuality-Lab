"""M01: Synthetic registration validation, not an authentication policy."""

from string import ascii_letters, digits


def validate_registration(age: int, username: str, password: str) -> bool:
    """Return whether all registration rules hold; reject incorrect types."""
    if not isinstance(age, int) or isinstance(age, bool):
        raise TypeError("age must be an integer, not bool")
    if not isinstance(username, str) or not isinstance(password, str):
        raise TypeError("username and password must be strings")

    if age < 18 or age > 65:
        return False
    if len(username) < 3 or len(username) > 16:
        return False
    if username[0] not in ascii_letters:
        return False
    if not all(char in ascii_letters + digits + "_" for char in username):
        return False

    if len(password) < 8 or len(password) > 32:
        return False
    if not all(32 <= ord(char) <= 126 for char in password):
        return False
    return (
        any(char in ascii_letters for char in password)
        and any(char in digits for char in password)
    )
