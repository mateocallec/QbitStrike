# Contributing to QbitStrike

Thank you for your interest in contributing to **QbitStrike**! This document outlines the process and guidelines to follow when submitting contributions.

---

## Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Code Style](#code-style)
- [Submitting Changes](#submitting-changes)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)
- [Security Issues](#security-issues)

---

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally:

```bash
   git clone https://github.com/your-username/QbitStrike.git
   cd QbitStrike
```

3. Create a virtual environment and install dependencies:

```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
```

4. Create a new branch for your contribution:

```bash
   git checkout -b feature/your-feature-name
```

---

## Development Setup

Make sure you have **Python 3.10+** installed. All development should be done inside a virtual environment.

If you intend to run circuits on a real QPU, configure your IBM API key in a local `.env` file:

```properties
IBM_API_KEY=your_ibm_api_key_here
```

Never commit this file — it is already listed in `.gitignore`.

---

## Code Style

This project follows standard Python conventions. Before submitting any code, please run the formatting script to ensure consistency:

```bash
bash scripts/format.sh
```

This script handles code formatting automatically. Contributions that do not pass formatting will be asked to reformat before merging.

Additional guidelines:

- Write code and comments in **English**
- Keep functions focused and well-documented with docstrings
- Avoid committing debug `print` statements
- Keep imports clean and grouped (stdlib, third-party, local)

---

## Submitting Changes

1. Ensure your branch is up to date with `main`:

```bash
   git fetch origin
   git rebase origin/main
```

2. Run the formatter:

```bash
   bash scripts/format.sh
```

3. Commit your changes with a clear, descriptive message:

```bash
   git commit -m "feat: add support for X algorithm"
```

4. Push your branch and open a **Pull Request** against `main` on GitHub
5. Describe what your PR does, why it is needed, and how it was tested

We recommend following the [Conventional Commits](https://www.conventionalcommits.org/) specification for commit messages (`feat:`, `fix:`, `docs:`, `refactor:`, etc.).

---

## Reporting Bugs

Please open a [GitHub Issue](https://github.com/mateocallec/QbitStrike/issues) and include:

- A clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Your Python version and OS
- Relevant output or error messages

---

## Suggesting Features

Open a [GitHub Issue](https://github.com/mateocallec/QbitStrike/issues) with the label `enhancement` and describe:

- The problem you are trying to solve
- Your proposed solution or idea
- Any relevant context or references

---

## Security Issues

Please **do not** open public issues for security vulnerabilities. See [SECURITY.md](SECURITY.md) for the responsible disclosure process.

---

## Contact

For any questions not covered here, reach out at [mateo@callec.net](mailto:mateo@callec.net).
