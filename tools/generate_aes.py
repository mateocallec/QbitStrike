import json
import os
import random

N_BITS = 3  # key size in bits
ROOT = os.path.join(os.path.dirname(__file__), "..")
OUT_DIR = os.path.join(ROOT, "generated")

# Ensure the output directory exists
os.makedirs(OUT_DIR, exist_ok=True)

key = random.randint(0, 2**N_BITS - 1)
plaintext_str = "Hello World!"
plaintext_val = sum(ord(c) for c in plaintext_str) % (2**N_BITS)
ciphertext_val = plaintext_val ^ key

print(f"[+] Generated key     : {key} (binary: {format(key, f'0{N_BITS}b')})")
print(f"[+] Plaintext value   : {plaintext_val} (from '{plaintext_str}')")
print(f"[+] Ciphertext value  : {ciphertext_val}")
print(f"[+] N_BITS            : {N_BITS}")

# Save key
with open(os.path.join(OUT_DIR, "tiny_aes_key.bin"), "wb") as f:
    f.write(key.to_bytes(1, byteorder="big"))

# Save ciphertext
with open(os.path.join(OUT_DIR, "cipher.bin"), "wb") as f:
    f.write(ciphertext_val.to_bytes(1, byteorder="big"))

# Save metadata (plaintext + n_bits so main.py knows the search space)
meta = {"plaintext": plaintext_val, "n_bits": N_BITS, "ciphertext": ciphertext_val}
with open(os.path.join(OUT_DIR, "cipher_meta.json"), "w") as f:
    json.dump(meta, f, indent=4)

print("\n[SUCCESS] Files saved in 'generated/': tiny_aes_key.bin, cipher.bin, cipher_meta.json")
print("[INFO] Run Grover with:")
print(
    f"  python3 main.py --alg grover --plaintext {plaintext_val} --ciphertext generated/cipher.bin --n_qubits {N_BITS}"
)
