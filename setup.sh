#!/bin/bash
echo "Setting up DICOM Viewer..."

# Check Python3 is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed."
    echo "Mac:     brew install python"
    echo "Ubuntu:  sudo apt install python3 python3-venv"
    exit 1
fi

# Create virtual environment
python3 -m venv venv
echo "Virtual environment created."

# Install dependencies
./venv/bin/pip install --quiet -r requirements.txt
echo "Dependencies installed."

# Install tkinter reminder (can't be pip installed)
python3 -c "import tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo ""
    echo "WARNING: tkinter is missing. Install it with:"
    echo "  Mac:    brew install python-tk"
    echo "  Ubuntu: sudo apt install python3-tk"
    exit 1
fi

echo ""
echo "Setup complete! Run the app with:"
echo "  ./run.sh"
