"""
QbitStrike
Copyright (c) 2026 Matéo Florian Callec mateo@callec.net
Licensed under the French Patriot License v1.0. See LICENSE in the project root or https://patriotlicense.org for details.
"""

import argparse
import importlib
import json
import math
import os
import random
import shutil

from cryptography.hazmat.primitives import serialization
from dotenv import load_dotenv

load_dotenv()


# =========================
# Utilities
# =========================
def setup_outputs(path: str):
    if os.path.exists(path):
        shutil.rmtree(path)
    os.makedirs(path)
    print(f"[+] Output folder '{path}' reset.")


def load_rsa_public_from_pem(pem_path: str):
    with open(pem_path, "rb") as f:
        public_key = serialization.load_pem_public_key(f.read())
    numbers = public_key.public_numbers()
    return numbers.n, numbers.e


def load_bin_key(bin_path: str) -> int:
    with open(bin_path, "rb") as f:
        key_bytes = f.read()
    return int.from_bytes(key_bytes, byteorder="big")


def choose_valid_a(N: int) -> int:
    while True:
        candidate = random.randint(2, N - 1)
        if math.gcd(candidate, N) == 1:
            return candidate


# =========================
# Main program
# =========================
def main():
    parser = argparse.ArgumentParser(
        description="Quantum Lab - Suite of quantum algorithms (educational)"
    )

    parser.add_argument(
        "--alg", choices=["shor", "grover"], required=True, help="Algorithm to run"
    )
    parser.add_argument(
        "--pem", type=str, help="RSA public key file in PEM format (for Shor)"
    )
    parser.add_argument("--a", type=int, help="Base for Shor (coprime with N)")
    parser.add_argument(
        "--plaintext",
        type=int,
        help="Known plaintext integer value (for Grover oracle)",
    )
    parser.add_argument(
        "--ciphertext",
        type=str,
        help="Path to ciphertext .bin file (for Grover oracle)",
    )
    parser.add_argument(
        "--n_qubits",
        type=int,
        help="Number of qubits (for Grover, auto-detected if omitted)",
    )
    parser.add_argument(
        "--shots",
        type=int,
        default=1024,
        help="Number of shots for the quantum simulator (default: 1024)",
    )
    parser.add_argument(
        "--environment",
        choices=["simulator", "qpu"],
        default="simulator",
        help="Execution environment: 'simulator' (default) or 'qpu' (IBM Quantum)",
    )

    args = parser.parse_args()

    # IBM API key (only needed for QPU)
    ibm_api_key = os.getenv("IBM_API_KEY")
    if args.environment == "qpu" and not ibm_api_key:
        print(
            "[ERROR] IBM_API_KEY not found in .env file. Required for --environment qpu."
        )
        return

    print(f"[+] Environment: {args.environment.upper()}")

    output_dir = "outputs"
    setup_outputs(output_dir)

    try:
        module_name = f"modules.{args.alg}"
        quantum_module = importlib.import_module(module_name)

        if args.alg == "shor":
            if not args.pem:
                raise ValueError("You must provide --pem to use Shor.")

            print(f"[+] Loading RSA public key from: {args.pem}")
            N, e = load_rsa_public_from_pem(args.pem)
            print(
                f"[+] Modulus N = {N}, RSA key size = {N.bit_length()} bits, public exponent e = {e}"
            )

            if args.a is None:
                print("[*] No 'a' provided. Selecting automatically...")
                a = choose_valid_a(N)
            else:
                a = args.a
                if math.gcd(a, N) != 1:
                    raise ValueError("'a' must be coprime with N.")
            print(f"[+] Selected a = {a}")

            n_count = 3
            print(f"[*] n_count fixed to {n_count} (circuit limitation)")

            print(f"\n[!] Running Shor on N={N} with {args.shots} shots...\n")
            f1, f2, counts = quantum_module.run(
                output_dir=output_dir,
                N=N,
                a=a,
                n_count=n_count,
                shots=args.shots,
                environment=args.environment,
                ibm_api_key=ibm_api_key,
            )

        elif args.alg == "grover":
            if not args.ciphertext:
                raise ValueError("You must provide --ciphertext for Grover.")
            if args.plaintext is None:
                raise ValueError("You must provide --plaintext for Grover.")

            ciphertext_val = load_bin_key(args.ciphertext)

            # Determine n_qubits: CLI arg > cipher_meta.json > fallback
            if args.n_qubits:
                n_qubits = args.n_qubits
            else:
                meta_path = os.path.join(
                    os.path.dirname(os.path.abspath(args.ciphertext)),
                    "cipher_meta.json",
                )
                if os.path.exists(meta_path):
                    with open(meta_path) as f:
                        meta = json.load(f)
                    n_qubits = meta["n_bits"]
                    print(f"[+] n_qubits loaded from cipher_meta.json: {n_qubits}")
                else:
                    n_qubits = max(3, ciphertext_val.bit_length())
                    print(f"[+] n_qubits auto-detected: {n_qubits}")

            print(f"[+] Ciphertext value : {ciphertext_val}")
            print(f"[+] Plaintext value  : {args.plaintext}")
            print(
                f"[+] Search space     : {n_qubits} qubits ({2**n_qubits} candidates)"
            )
            print(
                f"\n[!] Running Grover's algorithm with {n_qubits} qubits, {args.shots} shots...\n"
            )

            counts, found_key = quantum_module.run(
                output_dir=output_dir,
                n_qubits=n_qubits,
                plaintext=args.plaintext,
                ciphertext=ciphertext_val,
                shots=args.shots,
                environment=args.environment,
                ibm_api_key=ibm_api_key,
            )

            if found_key is not None:
                print(f"\n[RESULT] Most probable key candidate : {found_key}")
                print(
                    f"[VERIFY] {ciphertext_val} XOR {found_key} = {ciphertext_val ^ found_key} (expected plaintext: {args.plaintext})"
                )
                if (ciphertext_val ^ found_key) == args.plaintext:
                    print("[SUCCESS] Key verified correctly!")
                else:
                    print(
                        "[WARNING] Key does not match — try again (quantum noise or wrong parameters)"
                    )

        print(f"\n[+] Work completed. Check the '{output_dir}' folder.")

    except ImportError as e:
        print(f"[ERROR] Module '{args.alg}' not found in modules folder: {e}")
    except Exception as e:
        print(f"[ERROR] {e}")


if __name__ == "__main__":
    main()
