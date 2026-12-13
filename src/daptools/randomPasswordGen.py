#!/usr/bin/python
# -*- coding: utf-8 -*-
'''
randomPasswordGen - cryptographically secure password generation.

generate_password(length, alphabet=None) returns a password of the exact
requested length drawn uniformly from the chosen alphabet. Default alphabet
mixes letters, digits and punctuation. Uses the `secrets` module (CSPRNG) -
suitable for authentication material, unlike `random`.
'''

import string

import secrets

LETTERS = string.ascii_letters
DIGITS = string.digits
SPECIAL = '!@#$%^&*()_+}{'
DEFAULT_ALPHABET = LETTERS + DIGITS + SPECIAL


def generate_password(length, alphabet=DEFAULT_ALPHABET):
    """Return a cryptographically secure password of the exact given length."""
    if length <= 0:
        raise ValueError('password length must be positive')
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_paswd(length):
    """Backwards-compatible alias for generate_password()."""
    return generate_password(length)


if __name__ == '__main__':
    print(generate_password(16))
