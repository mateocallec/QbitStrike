# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-03-02

### Added

- Initial release of **QbitStrike**
- Shor's algorithm implementation for RSA public key factorization (`.pem` input)
- Grover's algorithm implementation for XOR-based key search (`.bin` ciphertext + known plaintext)
- Local simulation support via **Qiskit Aer** (`--environment simulator`)
- IBM Quantum QPU support via **Qiskit IBM Runtime SamplerV2** (`--environment qpu`)
- Automatic transpilation for QPU target backends using `generate_preset_pass_manager`
- `--shots` CLI argument to control the number of measurement shots (default: `1024`)
- `--environment` CLI argument to switch between `simulator` and `qpu`
- Auto-detection of `n_qubits` from `cipher_meta.json` for Grover runs
- Optimal Grover iteration count computed as `floor(π/4 * sqrt(2^n))`
- Phase kickback oracle using ancilla qubit in `|->` state
- Auto-generated circuit diagrams (`*_circuit.png`) and histograms (`*_histogram.png`)
- JSON result export (`results.json`) for every run
- `tools/generate_aes.py` — toy key and ciphertext generator with `cipher_meta.json` metadata
- `.env` support for `IBM_API_KEY` via `python-dotenv`
- `modules/` package structure with `shor.py` and `grover.py`

### Notes

- This release targets toy-sized keys only (2–8 bits) for educational purposes
- Real-world key sizes are not supported and are outside the scope of this project
