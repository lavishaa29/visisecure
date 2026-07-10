# VisiSecure — ATM Security Enhancement

A facial recognition-based system that detects masked individuals at ATMs and flags potential unauthorized access attempts, built on top of a simulated ATM interface.

## What it does

- Uses a webcam feed to detect whether a person's face is visible or covered (mask/face covering) before allowing an ATM transaction
- Flags masked/unverified faces as a potential security risk
- Runs on top of a working ATM simulation (balance check, withdrawal, etc.) backed by a local database, so the security check gates real ATM actions rather than running in isolation

## Results

- Improved detection accuracy by 15–20% through image preprocessing and dataset refinement
- Reduced false positives under varying lighting conditions

## Tech stack

- **Python**
- **OpenCV** — Haar Cascade frontal face detection (`haarcascade_frontalface_default.xml`)
- **Trained mask-detection model** (`VisiSecure_mask_model.h5`)
- **SQLite** — ATM account/transaction data (`atm_database.db`, `database.py`)
- Packaged as a standalone app (`main.spec`) for easy running without a Python setup

## Project structure

```
visisecure/
├── main.py                              # entry point — runs the ATM + security check
├── main.spec                            # PyInstaller spec for standalone packaging
├── atm.py                               # ATM logic (balance, withdrawal, etc.)
├── database.py                          # database access layer
├── atm_database.db                      # local SQLite database
├── VisiSecure_mask_model.h5             # trained mask-detection model
├── haarcascade_frontalface_default.xml  # OpenCV face detection cascade
├── VisiWebcam.ipynb                     # webcam testing notebook
├── single_test.ipynb                    # single-image detection testing
└── visisecure.ipynb                     # main development/experiment notebook
```

## Run it locally

```bash
git clone https://github.com/lavishaa29/visisecure.git
cd visisecure
python main.py
```
