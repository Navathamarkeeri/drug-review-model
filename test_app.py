"""Quick test to see if Streamlit can start"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import streamlit as st
    print("[OK] Streamlit imported successfully")
    
    import torch
    print("[OK] PyTorch imported successfully")
    
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    print("[OK] Transformers imported successfully")
    
    import pandas as pd
    print("[OK] Pandas imported successfully")
    
    print("\nAll imports successful! App should work.")
    print("\nTo run the app, use:")
    print("  streamlit run app.py")
    
except ImportError as e:
    print(f"[ERROR] Import error: {e}")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Error: {e}")
    sys.exit(1)

