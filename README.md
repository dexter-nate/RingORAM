# Ring ORAM

## Project Overview

This repository contains the implementation developed as part of my Bachelor's Thesis, focused on **Ring Oblivious Random Access Memory (ORAM)**.

The project provides a simplified Python implementation of the Ring ORAM protocol, exploring its core mechanisms for privacy-preserving remote storage access.

The implementation focuses on the main ORAM operations, including system initialization, data block access, path eviction, and bucket reshuffling.

## Project Structure

The repository is organized into the following directories:

```text
RingORAM/
├── Client/
├── Log/
├── Main/
├── Randomness/
├── Server/
├── Test/
├── Main.py
├── README.md
└── .gitignore
```

### Branches

- `master`: Main development branch containing the project implementation.

## Code Structure

The source code is organized into separate components:

| Directory / File | Description |
|---|---|
| `Client/` | Client-side components and operations. |
| `Log/` | Logging-related components. |
| `Main/` | Core Ring ORAM implementation and main operations. |
| `Randomness/` | Randomness-related components used by the implementation. |
| `Server/` | Server-side storage components and operations. |
| `Test/` | Project tests and testing-related components. |
| `Main.py` | Main entry point used to initialize the Ring ORAM system and demonstrate read/write operations. |

The implementation includes the following main functionalities:

- **Initialization:** Creation of the Ring ORAM structure, including buckets and position maps.
- **Block Access:** Reading and writing data blocks while updating their positions.
- **Path Eviction:** Periodic eviction operations to maintain the ORAM structure.
- **Early Reshuffling:** Bucket reshuffling to preserve the required storage organization.

## Technologies and Tools

- **Programming Language:** Python.
- **Version Control:** Git and GitHub.

## How to Run

The main entry point is `Main.py`.

Run the implementation using:

```bash
python Main.py
```

Make sure Python is installed and that the required project dependencies are available.

## References

The project is based on the Ring ORAM protocol and its underlying concepts.

For further details, refer to the bibliography and references included in the Bachelor's Thesis.
