"""
QbitStrike
Copyright (c) 2026 Matéo Florian Callec mateo@callec.net
Licensed under the French Patriot License v1.0. See LICENSE in the project root or https://patriotlicense.org for details.
"""

import json
import math
import os
import random
from fractions import Fraction

import matplotlib.pyplot as plt
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import QFT
from qiskit.visualization import plot_histogram
from qiskit_aer import Aer


def build_shor_circuit(n_count: int, n_work: int):
    """
    Simplified Shor circuit (educational version).
    """
    qc = QuantumCircuit(n_count + n_work, n_count)

    qc.h(range(n_count))
    qc.x(n_count)
    qc.barrier()

    for i in range(min(n_count, n_work)):
        qc.cx(i, n_count + i)
    qc.barrier()

    iqft = QFT(num_qubits=n_count, inverse=True).to_gate()
    qc.append(iqft, range(n_count))

    qc.measure(range(n_count), range(n_count))
    return qc


def find_factors(counts, n_count, a, N):
    """
    Attempts to extract factors from measurements.
    """
    sorted_counts = sorted(counts.items(), key=lambda item: item[1], reverse=True)

    for bitstring, _ in sorted_counts:
        decimal = int(bitstring, 2)
        phase = decimal / (2**n_count)
        if phase == 0:
            continue

        r = Fraction(phase).limit_denominator(N).denominator

        if r % 2 == 0:
            f1 = math.gcd(pow(a, r // 2, N) - 1, N)
            f2 = math.gcd(pow(a, r // 2, N) + 1, N)

            if 1 < f1 < N and (f1 * (N // f1) == N):
                return f1, N // f1
            if 1 < f2 < N and (f2 * (N // f2) == N):
                return f2, N // f2

    return None, None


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
    N=15,
    a=None,
    n_count=None,
    shots=1024,
    environment="simulator",
    ibm_api_key=None,
):
    print(f"[*] Running Shor: N={N}, shots={shots} ({environment})")

    if a is None:
        valid_as = [x for x in range(2, N) if math.gcd(x, N) == 1]
        a = random.choice(valid_as)
        print(f"[*] Automatically selected 'a': {a}")
    elif math.gcd(a, N) != 1:
        raise ValueError(f"'a' ({a}) must be coprime with N ({N}).")

    if n_count is None:
        n_count = max(3, N.bit_length() + 1)
    n_work = N.bit_length()

    circuit = build_shor_circuit(n_count, n_work)
    counts = run_circuit(circuit, environment, ibm_api_key, shots)
    f1, f2 = find_factors(counts, n_count, a, N)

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

    dark_style = {
        "backgroundcolor": "#212121",
        "linecolor": "#FFFFFF",
        "textcolor": "#FFFFFF",
        "gatefacecolor": "#333333",
        "fontsize": 12,
    }

    fig_circuit = circuit.draw("mpl", style=dark_style)
    fig_circuit.savefig(
        os.path.join(output_dir, "shor_circuit.png"), facecolor="#212121"
    )
    plt.close(fig_circuit)

    plt.figure(figsize=(12, 7))
    ax = plt.gca()
    plot_histogram(counts, ax=ax, color="#0450B5")
    plt.title(f"Shor N={N}, a={a} | Factors: {f1}, {f2}", pad=30, fontsize=14)
    plt.tight_layout()
    plt.subplots_adjust(top=0.85)
    plt.savefig(os.path.join(output_dir, "shor_histogram.png"), facecolor="#212121")
    plt.close()

    results = {
        "N": N,
        "a": a,
        "n_count": n_count,
        "n_work": n_work,
        "shots": shots,
        "environment": environment,
        "counts": counts,
        "factors": [int(f1), int(f2)] if f1 else None,
    }

    with open(os.path.join(output_dir, "results.json"), "w") as f:
        json.dump(results, f, indent=4)

    if f1:
        print(f"[SUCCESS] Factors found: {f1} × {f2} = {N}")
    else:
        print("[FAILED] Factorization failed")

    return f1, f2, counts
