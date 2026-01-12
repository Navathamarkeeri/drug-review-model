"""
Deployment Verification Script
Checks if the project is ready for deployment
"""

import os
import sys

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ {description}: {filepath} - NOT FOUND")
        return False

def check_directory_exists(dirpath, description):
    """Check if a directory exists"""
    if os.path.exists(dirpath) and os.path.isdir(dirpath):
        files = os.listdir(dirpath)
        print(f"✅ {description}: {dirpath} ({len(files)} files)")
        return True
    else:
        print(f"❌ {description}: {dirpath} - NOT FOUND")
        return False

def main():
    print("="*60)
    print("DEPLOYMENT VERIFICATION CHECKLIST")
    print("="*60)
    print()
    
    all_checks = []
    
    # Core application files
    print("\n📄 Core Application Files:")
    print("-" * 60)
    all_checks.append(check_file_exists("app.py", "Main Streamlit app"))
    all_checks.append(check_file_exists("predict.py", "CLI prediction script"))
    all_checks.append(check_file_exists("requirements.txt", "Dependencies file"))
    all_checks.append(check_file_exists("README.md", "Project README"))
    
    # Model files
    print("\n🤖 Model Files:")
    print("-" * 60)
    all_checks.append(check_file_exists("models/lsnet_model.pth", "LSNet model"))
    all_checks.append(check_directory_exists("models/transformer_model", "Transformer model directory"))
    all_checks.append(check_directory_exists("models/transformer_tokenizer", "Transformer tokenizer directory"))
    all_checks.append(check_file_exists("models/transformer_metadata.pth", "Transformer metadata"))
    
    # Deployment files
    print("\n🚀 Deployment Files:")
    print("-" * 60)
    all_checks.append(check_file_exists(".streamlit/config.toml", "Streamlit config"))
    all_checks.append(check_file_exists("Procfile", "Heroku Procfile"))
    all_checks.append(check_file_exists("setup.sh", "Heroku setup script"))
    all_checks.append(check_file_exists("Dockerfile", "Docker configuration"))
    all_checks.append(check_file_exists("DEPLOYMENT.md", "Deployment guide"))
    all_checks.append(check_file_exists("DEPLOYMENT_CHECKLIST.md", "Deployment checklist"))
    
    # Check model directory contents
    print("\n📦 Model Directory Contents:")
    print("-" * 60)
    if os.path.exists("models"):
        transformer_model_path = "models/transformer_model"
        if os.path.exists(transformer_model_path):
            files = os.listdir(transformer_model_path)
            print(f"Transformer model files: {', '.join(files)}")
        
        transformer_tokenizer_path = "models/transformer_tokenizer"
        if os.path.exists(transformer_tokenizer_path):
            files = os.listdir(transformer_tokenizer_path)
            print(f"Tokenizer files: {', '.join(files)}")
    
    # Check requirements
    print("\n📋 Requirements Check:")
    print("-" * 60)
    try:
        with open("requirements.txt", "r") as f:
            requirements = f.read().strip().split("\n")
            print(f"✅ Found {len(requirements)} dependencies")
            for req in requirements[:5]:  # Show first 5
                print(f"   - {req}")
            if len(requirements) > 5:
                print(f"   ... and {len(requirements) - 5} more")
    except Exception as e:
        print(f"❌ Error reading requirements.txt: {e}")
        all_checks.append(False)
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    passed = sum(all_checks)
    total = len(all_checks)
    print(f"✅ Passed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All checks passed! Project is ready for deployment.")
        print("\nNext steps:")
        print("1. Review DEPLOYMENT.md for deployment instructions")
        print("2. Choose your deployment platform (Streamlit Cloud recommended)")
        print("3. Follow platform-specific setup steps")
        return 0
    else:
        print(f"\n⚠️  {total - passed} check(s) failed. Please review the issues above.")
        print("\nCommon issues:")
        print("- Models not trained: Run the training notebook")
        print("- Missing files: Check if files were deleted or moved")
        print("- Deployment files: They should be created automatically")
        return 1

if __name__ == "__main__":
    sys.exit(main())
