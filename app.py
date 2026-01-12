"""
Drug Review Text Classification App
A Streamlit web application for classifying drug review effectiveness
"""

import streamlit as st
import torch
import torch.nn as nn
import pandas as pd
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os
import re
from collections import Counter

# Page configuration
st.set_page_config(
    page_title="Drug Review Classifier",
    page_icon="💊",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .prediction-box {
        padding: 1.5rem;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# LSNet Model Architecture (must match training)
class LSNetText(nn.Module):
    """Lightweight Spatial Network for text classification"""
    def __init__(self, vocab_size, embed_dim=128, num_filters=100, filter_sizes=[3, 4, 5], num_classes=5, dropout=0.5):
        super(LSNetText, self).__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.convs = nn.ModuleList([
            nn.Conv1d(embed_dim, num_filters, kernel_size=fs) for fs in filter_sizes
        ])
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Sequential(
            nn.Linear(len(filter_sizes) * num_filters, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout * 0.5),
            nn.Linear(128, num_classes)
        )
        
    def forward(self, x):
        x = self.embedding(x)
        x = x.permute(0, 2, 1)
        conv_outputs = []
        for conv in self.convs:
            conv_out = torch.relu(conv(x))
            pooled = torch.max_pool1d(conv_out, kernel_size=conv_out.size(2)).squeeze(2)
            conv_outputs.append(pooled)
        x = torch.cat(conv_outputs, dim=1)
        x = self.dropout(x)
        x = self.classifier(x)
        return x

# Helper functions
def clean_text(text):
    """Basic text cleaning"""
    if pd.isna(text) or text == '':
        return ''
    text = str(text)
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text

def text_to_sequence(text, vocab, max_len=512):
    """Convert text to sequence of indices"""
    words = text.lower().split()
    sequence = [vocab.get(word, vocab.get('<UNK>', 1)) for word in words]
    if len(sequence) > max_len:
        sequence = sequence[:max_len]
    else:
        sequence = sequence + [vocab.get('<PAD>', 0)] * (max_len - len(sequence))
    return sequence

@st.cache_resource
def load_models():
    """Load trained models"""
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    models_loaded = {'lsnet': False, 'transformer': False}
    models = {}
    
    # Load LSNet model
    lsnet_path = 'models/lsnet_model.pth'
    if os.path.exists(lsnet_path):
        try:
            # Use weights_only=False for PyTorch 2.6+ compatibility
            checkpoint = torch.load(lsnet_path, map_location=device, weights_only=False)
            vocab = checkpoint.get('vocab', {})
            vocab_size = checkpoint.get('vocab_size', len(vocab))
            num_classes = checkpoint.get('num_classes', 5)
            max_seq_len = checkpoint.get('max_seq_len', 512)
            
            model_lsnet = LSNetText(
                vocab_size=vocab_size,
                embed_dim=128,
                num_filters=100,
                filter_sizes=[3, 4, 5],
                num_classes=num_classes,
                dropout=0.5
            ).to(device)
            model_lsnet.load_state_dict(checkpoint['model_state_dict'])
            model_lsnet.eval()
            
            models['lsnet'] = {
                'model': model_lsnet,
                'vocab': vocab,
                'max_seq_len': max_seq_len,
                'class_names': checkpoint.get('class_names', ['Class 0', 'Class 1', 'Class 2', 'Class 3', 'Class 4']),
                'device': device
            }
            models_loaded['lsnet'] = True
        except Exception as e:
            st.error(f"Error loading LSNet model: {e}")
    
    # Load Transformer model
    transformer_path = os.path.abspath('models/transformer_model')
    transformer_tokenizer_path = os.path.abspath('models/transformer_tokenizer')
    
    if os.path.exists(transformer_path) and os.path.isdir(transformer_path):
        try:
            # Check if tokenizer directory exists, use it if available
            if os.path.exists(transformer_tokenizer_path):
                tokenizer = AutoTokenizer.from_pretrained(transformer_tokenizer_path, local_files_only=True)
            else:
                tokenizer = AutoTokenizer.from_pretrained(transformer_path, local_files_only=True)
            
            model_transformer = AutoModelForSequenceClassification.from_pretrained(transformer_path, local_files_only=True)
            model_transformer.to(device)
            model_transformer.eval()
            
            metadata_path = 'models/transformer_metadata.pth'
            if os.path.exists(metadata_path):
                metadata = torch.load(metadata_path, map_location=device, weights_only=False)
                class_names = metadata.get('class_names', ['Class 0', 'Class 1', 'Class 2', 'Class 3', 'Class 4'])
            else:
                class_names = ['Class 0', 'Class 1', 'Class 2', 'Class 3', 'Class 4']
            
            models['transformer'] = {
                'model': model_transformer,
                'tokenizer': tokenizer,
                'class_names': class_names,
                'device': device
            }
            models_loaded['transformer'] = True
        except Exception as e:
            st.error(f"Error loading Transformer model: {e}")
    
    return models, models_loaded

def predict_lsnet(text, model_info):
    """Predict using LSNet model"""
    text = clean_text(text)
    if not text:
        return None, None
    
    vocab = model_info['vocab']
    max_seq_len = model_info['max_seq_len']
    model = model_info['model']
    device = model_info['device']
    class_names = model_info['class_names']
    
    sequence = text_to_sequence(text, vocab, max_seq_len)
    sequence_tensor = torch.tensor([sequence], dtype=torch.long).to(device)
    
    with torch.no_grad():
        outputs = model(sequence_tensor)
        probabilities = torch.softmax(outputs, dim=1)
        predicted_class = torch.argmax(probabilities, dim=1).item()
        confidence = probabilities[0][predicted_class].item()
    
    return class_names[predicted_class], confidence

def predict_transformer(text, model_info):
    """Predict using Transformer model"""
    text = clean_text(text)
    if not text:
        return None, None
    
    tokenizer = model_info['tokenizer']
    model = model_info['model']
    device = model_info['device']
    class_names = model_info['class_names']
    
    encoding = tokenizer(
        text,
        truncation=True,
        padding='max_length',
        max_length=512,
        return_tensors='pt'
    ).to(device)
    
    with torch.no_grad():
        outputs = model(**encoding)
        probabilities = torch.softmax(outputs.logits, dim=1)
        predicted_class = torch.argmax(probabilities, dim=1).item()
        confidence = probabilities[0][predicted_class].item()
    
    return class_names[predicted_class], confidence

# Main App
def main():
    st.markdown('<h1 class="main-header">💊 Drug Review Effectiveness Classifier</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    This app classifies drug reviews to predict their effectiveness using two models:
    - **LSNet**: A lightweight CNN-based model
    - **Transformer**: A pre-trained BERT-based model
    """)
    
    # Load models
    with st.spinner("Loading models..."):
        models, models_loaded = load_models()
    
    if not any(models_loaded.values()):
        st.error("⚠️ No trained models found! Please train the models first using the notebook.")
        st.info("To train models, run the training cells in `image_classification_lsnet_transformers.ipynb`")
        return
    
    # Sidebar for model selection
    st.sidebar.header("Model Selection")
    available_models = []
    if models_loaded['lsnet']:
        available_models.append("LSNet")
    if models_loaded['transformer']:
        available_models.append("Transformer")
    
    if not available_models:
        st.error("No models available!")
        return
    
    selected_model = st.sidebar.selectbox("Choose a model:", available_models)
    
    # Main input area
    st.header("📝 Enter Drug Review")
    
    # Text input options
    input_method = st.radio("Input method:", ["Manual Entry", "Upload File"])
    
    if input_method == "Manual Entry":
        # Combine text fields
        st.subheader("Review Details")
        benefits = st.text_area("Benefits Review:", height=100, 
                                placeholder="Enter the benefits you experienced...")
        side_effects = st.text_area("Side Effects Review:", height=100,
                                    placeholder="Enter any side effects you experienced...")
        comments = st.text_area("Additional Comments:", height=100,
                               placeholder="Enter any additional comments...")
        
        # Combine reviews
        combined_text = f"{benefits} {side_effects} {comments}".strip()
        
    else:
        uploaded_file = st.file_uploader("Upload a TSV/CSV file", type=['tsv', 'csv'])
        if uploaded_file:
            try:
                if uploaded_file.name.endswith('.tsv'):
                    df = pd.read_csv(uploaded_file, sep='\t', encoding='utf-8', on_bad_lines='skip')
                else:
                    df = pd.read_csv(uploaded_file, encoding='utf-8', on_bad_lines='skip')
                
                st.dataframe(df.head())
                
                # Try to find review columns
                review_cols = [col for col in df.columns if 'review' in col.lower() or 'comment' in col.lower()]
                if review_cols:
                    selected_col = st.selectbox("Select review column:", review_cols)
                    combined_text = ' '.join(df[selected_col].dropna().astype(str).tolist()[:10])  # First 10 rows
                else:
                    st.warning("Could not find review columns. Using first text column.")
                    combined_text = ' '.join(df.iloc[:, 0].dropna().astype(str).tolist()[:10])
            except Exception as e:
                st.error(f"Error reading file: {e}")
                combined_text = ""
        else:
            combined_text = ""
    
    # Prediction button
    if st.button("🔮 Predict Effectiveness", type="primary"):
        if not combined_text or len(combined_text.strip()) < 10:
            st.warning("Please enter at least 10 characters of review text.")
        else:
            with st.spinner("Analyzing review..."):
                if selected_model == "LSNet" and models_loaded['lsnet']:
                    prediction, confidence = predict_lsnet(combined_text, models['lsnet'])
                    model_name = "LSNet"
                elif selected_model == "Transformer" and models_loaded['transformer']:
                    prediction, confidence = predict_transformer(combined_text, models['transformer'])
                    model_name = "Transformer"
                else:
                    st.error("Selected model not available!")
                    return
                
                if prediction:
                    # Display results
                    st.markdown("---")
                    st.markdown('<div class="prediction-box">', unsafe_allow_html=True)
                    st.header("📊 Prediction Results")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Predicted Effectiveness", prediction)
                    with col2:
                        st.metric("Confidence", f"{confidence*100:.2f}%")
                    
                    # Confidence bar
                    st.progress(confidence)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Show both models if both are available
                    if len(available_models) > 1:
                        st.markdown("---")
                        st.subheader("🔀 Compare Both Models")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            if models_loaded['lsnet']:
                                pred1, conf1 = predict_lsnet(combined_text, models['lsnet'])
                                st.write("**LSNet Prediction:**")
                                st.write(f"Effectiveness: {pred1}")
                                st.write(f"Confidence: {conf1*100:.2f}%")
                        
                        with col2:
                            if models_loaded['transformer']:
                                pred2, conf2 = predict_transformer(combined_text, models['transformer'])
                                st.write("**Transformer Prediction:**")
                                st.write(f"Effectiveness: {pred2}")
                                st.write(f"Confidence: {conf2*100:.2f}%")
    
    # Information section
    with st.expander("ℹ️ About the Models"):
        st.markdown("""
        ### LSNet (Lightweight Spatial Network)
        - CNN-based architecture with word embeddings
        - Fast inference time
        - Lightweight model size
        
        ### Transformer (DistilBERT)
        - Pre-trained transformer model
        - Better understanding of context
        - Higher accuracy on complex texts
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray;'>
        Drug Review Classification App | Built with Streamlit
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

