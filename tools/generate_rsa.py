from math import gcd
import os

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "generated")
os.makedirs(OUT_DIR, exist_ok=True)

def generate_tiny_rsa_public():
    """
    Generates a pedagogical RSA public key with N = 15 (3 × 5)
    and a small exponent e coprime with phi(N).

    WARNING: This key is NOT secure and should not be used in real cryptography.
    """
    # Fix N = 15 (3 × 5)
    p = 3
    q = 5
    N = p * q
    phi = (p - 1) * (q - 1)

    # Choose an exponent coprime with phi
    for candidate in [3, 5, 7]:
        if candidate < N and gcd(candidate, phi) == 1:
            e = candidate
            break
    else:
        raise ValueError("Could not find a valid exponent.")

    print(f"[+] p = {p}")
    print(f"[+] q = {q}")
    print(f"[+] N = {N} (bits: {N.bit_length()})")
    print(f"[+] e = {e}")

    # Create the public key
    public_numbers = rsa.RSAPublicNumbers(e, N)
    public_key = public_numbers.public_key()

    # Export to PEM format
    pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )

    output_path = os.path.join(OUT_DIR, "tiny_rsa_public.pem")
    with open(output_path, "wb") as f:
        f.write(pem)

    print(f"[+] Public key generated in 'generated/': tiny_rsa_public.pem")


if __name__ == "__main__":
    generate_tiny_rsa_public()
