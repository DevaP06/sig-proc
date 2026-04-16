# ECGenius

A powerful and intuitive application for digitizing paper ECG records. 

## Overview

ECGenius allows you to transform paper ECG image scans into precise digital signals. This tool is designed to assist in the analysis and research of cardiac data from legacy paper records.

![fullscan](fullScan.png)

## Key Features

- **Automated Lead Detection**: Easily define regions of interest for each ECG lead.
- **High Fidelity Extraction**: Converts visual grid data into structured numerical signals.
- **Export Options**: Export extracted data in various formats (CSV, Tab-delimited, etc.).
- **Dark Mode**: Modern, eyes-friendly interface for prolonged research sessions.

## Installation & Setup

1. **Python**: Requires Python 3.6.8.
2. **Environment**: Use a virtual environment to manage dependencies.
3. **Run**:
   ```powershell
   .\.venv\Scripts\python -m fbs run
   ```

## User Guide

For detailed instructions on how to use ECGenius, please refer to the [User Guide](USER-GUIDE.md).

## Technical Details

ECGenius is built using:
- **PyQt5**: For the cross-platform GUI.
- **OpenCV**: For medical-grade image processing.
- **fbs**: For professional deployment and packaging.

---
© 2026 ECGenius Project
