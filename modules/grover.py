"""
QbitStrike
Copyright (c) 2026 Matéo Florian Callec mateo@callec.net
Licensed under the French Patriot License v1.0. See LICENSE in the project root or https://patriotlicense.org for details.
"""

import json
import os

import matplotlib.pyplot as plt
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.visualization import plot_histogram
from qiskit_aer import Aer


def build_grover_circuit(n_qubits: int, plaintext: int, ciphertext: int):
    """
    Builds a Grover circuit to find the key 'k' such that k XOR ciphertext = plaintext.
    """
    target_key = plaintext ^ ciphertext
    n_iterations = int(np.floor(np.pi / 4 * np.sqrt(2**n_qubits)))
    if n_iterations == 0:
        n_iterations = 1

    qc = QuantumCircuit(n_qubits + 1, n_qubits)

    qc.h(range(n_qubits))
    qc.x(n_qubits)
    qc.h(n_qubits)
    qc.barrier()

    for _ in range(n_iterations):
        # Oracle
        binary_key = format(target_key, f"0{n_qubits}b")
        for i, bit in enumerate(reversed(binary_key)):
            if bit == "0":
                qc.x(i)
        qc.mcx(list(range(n_qubits)), n_qubits)
        for i, bit in enumerate(reversed(binary_key)):
            if bit == "0":
                qc.x(i)
        qc.barrier()

        # Diffusion Operator
        qc.h(range(n_qubits))
        qc.x(range(n_qubits))
        qc.h(n_qubits - 1)
        qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        qc.h(n_qubits - 1)
        qc.x(range(n_qubits))
        qc.h(range(n_qubits))
        qc.barrier()

    qc.measure(range(n_qubits), range(n_qubits))
    return qc, target_key


def run_circuit(circuit, environment, ibm_api_key, shots):
    if environment == "qpu":
        from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
        from qiskit_ibm_runtime import QiskitRuntimeService
        from qiskit_ibm_runtime import SamplerV2 as Sampler

        print("[*] Connecting to IBM Quantum (QPU)...")
        service = QiskitRuntimeService(
            channel="ibm_quantum_platform", token=ibm_api_key
        )
        backend = service.least_busy(
            min_num_qubits=circuit.num_qubits, operational=True, simulator=False
        )
        print(f"[+] Selected QPU backend: {backend.name}")

        pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
        t_circuit = pm.run(circuit)

        sampler = Sampler(backend)
        job = sampler.run([t_circuit], shots=shots)
        result = job.result()

        pub_result = result[0]
        reg_name = list(pub_result.data.keys())[0]
        counts = pub_result.data[reg_name].get_counts()
    else:
        print("[*] Using local Aer simulator.")
        backend = Aer.get_backend("qasm_simulator")
        t_circuit = transpile(circuit, backend)
        job = backend.run(t_circuit, shots=shots)
        counts = job.result().get_counts()

    return counts


def run(
    output_dir,
    n_qubits=3,
    plaintext=0,
    ciphertext=0,
    shots=1024,
    environment="simulator",
    ibm_api_key=None,
):
    expected_key = plaintext ^ ciphertext
    print(
        f"[*] Target key (Plaintext {plaintext} ^ Ciphertext {ciphertext}): {expected_key}"
    )

    circuit, _ = build_grover_circuit(n_qubits, plaintext, ciphertext)
    counts = run_circuit(circuit, environment, ibm_api_key, shots)

    found_key_str = max(counts, key=counts.get)
    found_key = int(found_key_str, 2)
    print(f"[DEBUG] Raw bitstring: {found_key_str} → Integer Key: {found_key}")

    # Dark & bold style setup
    os.makedirs(output_dir, exist_ok=True)
    plt.style.use("dark_background")
    plt.rcParams.update(
        {
            "font.weight": "bold",
            "axes.labelweight": "bold",
            "axes.titleweight": "bold",
            "figure.facecolor": "#212121",
            "axes.facecolor": "#212121",
        }
    )

    grover_style = {
        "backgroundcolor": "#212121",
        "linecolor": "#FFFFFF",
        "textcolor": "#FFFFFF",
        "gatefacecolor": "#333333",
        "fontsize": 12,
    }

    fig_circuit = circuit.draw("mpl", style=grover_style)
    fig_circuit.savefig(
        os.path.join(output_dir, "grover_circuit.png"), facecolor="#212121"
    )
    plt.close(fig_circuit)

    plt.figure(figsize=(12, 7))
    ax = plt.gca()
    plot_histogram(counts, ax=ax, color="#0450B5")
    plt.title(
        f"Grover: Expected {expected_key}, Found {found_key}", pad=30, fontsize=14
    )
    plt.tight_layout()
    plt.subplots_adjust(top=0.85)
    plt.savefig(os.path.join(output_dir, "grover_histogram.png"), facecolor="#212121")
    plt.close()

    results = {
        "n_qubits": n_qubits,
        "plaintext": plaintext,
        "ciphertext": ciphertext,
        "expected_key": expected_key,
        "found_key": found_key,
        "match": (expected_key == found_key),
        "counts": counts,
    }

    with open(os.path.join(output_dir, "results.json"), "w") as f:
        json.dump(results, f, indent=4)

    if expected_key == found_key:
        print(f"[SUCCESS] Key matches! Key: {found_key}")
    else:
        print(f"[WARNING] Key mismatch. Found {found_key}, expected {expected_key}")

    return counts, found_key
