"""
Setup script for Drug Review Classification Project
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("✗ Error installing requirements")
        return False

def check_files():
    """Check if required files exist"""
    print("\nChecking required files...")
    required_files = [
        "drugLibTrain_raw.tsv",
        "drugLibTest_raw.tsv",
        "image_classification_lsnet_transformers.ipynb"
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✓ {file} found")
        else:
            print(f"✗ {file} not found")
            missing_files.append(file)
    
    if missing_files:
        print(f"\nWarning: {len(missing_files)} file(s) missing. Please ensure all data files are present.")
        return False
    return True

def create_directories():
    """Create necessary directories"""
    print("\nCreating directories...")
    directories = ["models"]
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✓ Created {directory}/ directory")
        else:
            print(f"✓ {directory}/ directory already exists")

def main():
    print("="*50)
    print("Drug Review Classification - Setup")
    print("="*50)
    print()
    
    # Install requirements
    if not install_requirements():
        print("\nSetup failed. Please install requirements manually:")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    
    # Check files
    check_files()
    
    # Create directories
    create_directories()
    
    print("\n" + "="*50)
    print("Setup Complete!")
    print("="*50)
    print("\nNext steps:")
    print("1. Open image_classification_lsnet_transformers.ipynb")
    print("2. Run all cells to train the models")
    print("3. Run 'streamlit run app.py' to start the web app")
    print("\nOr use 'python predict.py \"your review text\"' for CLI predictions")
    print("="*50)

if __name__ == "__main__":
    main()

