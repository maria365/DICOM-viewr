# DICOM Viewer

A local desktop app to open and inspect DICOM medical image files. Displays the scan image and all metadata tags.

## Requirements

- Python 3.8 or higher
- Mac or Linux

## Setup (first time only)

**1. Clone the repo**
```bash
git clone https://github.com/maria365/DICOM-viewr.git
cd dicom-viewer
```

**2. Install tkinter** (required for the GUI — do this before setup.sh)

- Mac:
```bash
brew install python-tk
```
- Ubuntu/Debian:
```bash
sudo apt install python3-tk
```

**3. Run the setup script** (creates the virtual environment and installs dependencies)
```bash
chmod +x setup.sh
./setup.sh
```

## Run the app

```bash
./run.sh
```

## How to use

1. Click **"Open DICOM File"** and select a `.dcm` file
2. The scan image appears on the left
3. All metadata tags appear on the right
4. Use the **Filter** box to search tags by name or value (e.g. type `date`, `patient`, `modality`)

## Important — patient data privacy

DICOM files contain sensitive patient information. When using this app:
- Only open files on a personal or authorized work device
- Do not store DICOM files in public cloud folders (Dropbox, Google Drive) unless HIPAA/PIPEDA compliant
- Enable full-disk encryption (FileVault on Mac) on any device storing DICOM files
- This app is read-only — it never modifies or transmits your files
