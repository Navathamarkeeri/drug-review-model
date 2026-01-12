"""
Command-line script for drug review classification
Usage: python predict.py "your review text here"
"""

import sys
import torch
import torch.nn as nn
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import os
import re
import pandas as pd

# LSNet Model Architecture
class LSNetText(nn.Module):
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

def load_lsnet_model(model_path, device):
    """Load LSNet model"""
    # Use weights_only=False for PyTorch 2.6+ compatibility
    checkpoint = torch.load(model_path, map_location=device, weights_only=False)
    vocab = checkpoint.get('vocab', {})
    vocab_size = checkpoint.get('vocab_size', len(vocab))
    num_classes = checkpoint.get('num_classes', 5)
    max_seq_len = checkpoint.get('max_seq_len', 512)
    class_names = checkpoint.get('class_names', ['Class 0', 'Class 1', 'Class 2', 'Class 3', 'Class 4'])
    
    model = LSNetText(
        vocab_size=vocab_size,
        embed_dim=128,
        num_filters=100,
        filter_sizes=[3, 4, 5],
        num_classes=num_classes,
        dropout=0.5
    ).to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.eval()
    
    return model, vocab, max_seq_len, class_names

def load_transformer_model(model_path, device):
    """Load Transformer model"""
    # Use local_files_only=True to ensure we use local model files
    tokenizer = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
    model = AutoModelForSequenceClassification.from_pretrained(model_path, local_files_only=True)
    model.to(device)
    model.eval()
    
    metadata_path = os.path.join(os.path.dirname(model_path), 'transformer_metadata.pth')
    if os.path.exists(metadata_path):
        metadata = torch.load(metadata_path, map_location=device, weights_only=False)
        class_names = metadata.get('class_names', ['Class 0', 'Class 1', 'Class 2', 'Class 3', 'Class 4'])
    else:
        class_names = ['Class 0', 'Class 1', 'Class 2', 'Class 3', 'Class 4']
    
    return model, tokenizer, class_names

def predict_lsnet(text, model, vocab, max_seq_len, class_names, device):
    """Predict using LSNet"""
    text = clean_text(text)
    if not text:
        return None, None
    
    sequence = text_to_sequence(text, vocab, max_seq_len)
    sequence_tensor = torch.tensor([sequence], dtype=torch.long).to(device)
    
    with torch.no_grad():
        outputs = model(sequence_tensor)
        probabilities = torch.softmax(outputs, dim=1)
        predicted_class = torch.argmax(probabilities, dim=1).item()
        confidence = probabilities[0][predicted_class].item()
    
    return class_names[predicted_class], confidence

def predict_transformer(text, model, tokenizer, class_names, device):
    """Predict using Transformer"""
    text = clean_text(text)
    if not text:
        return None, None
    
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

def main():
    if len(sys.argv) < 2:
        print("Usage: python predict.py \"your review text here\" [--model lsnet|transformer]")
        print("\nExample:")
        print('  python predict.py "This medication worked great for me!"')
        print('  python predict.py "This medication worked great!" --model transformer')
        sys.exit(1)
    
    text = sys.argv[1]
    model_type = 'lsnet'  # default
    
    if '--model' in sys.argv:
        idx = sys.argv.index('--model')
        if idx + 1 < len(sys.argv):
            model_type = sys.argv[idx + 1].lower()
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}\n")
    
    if model_type == 'lsnet':
        model_path = 'models/lsnet_model.pth'
        if not os.path.exists(model_path):
            print(f"Error: Model not found at {model_path}")
            print("Please train the model first using the notebook.")
            sys.exit(1)
        
        print("Loading LSNet model...")
        model, vocab, max_seq_len, class_names = load_lsnet_model(model_path, device)
        print("Making prediction...")
        prediction, confidence = predict_lsnet(text, model, vocab, max_seq_len, class_names, device)
        
    elif model_type == 'transformer':
        model_path = 'models/transformer_model'
        if not os.path.exists(model_path):
            print(f"Error: Model not found at {model_path}")
            print("Please train the model first using the notebook.")
            sys.exit(1)
        
        print("Loading Transformer model...")
        model, tokenizer, class_names = load_transformer_model(model_path, device)
        print("Making prediction...")
        prediction, confidence = predict_transformer(text, model, tokenizer, class_names, device)
        
    else:
        print(f"Error: Unknown model type '{model_type}'. Use 'lsnet' or 'transformer'.")
        sys.exit(1)
    
    if prediction:
        print("\n" + "="*50)
        print("PREDICTION RESULTS")
        print("="*50)
        print(f"Review Text: {text[:100]}...")
        print(f"\nPredicted Effectiveness: {prediction}")
        print(f"Confidence: {confidence*100:.2f}%")
        print("="*50)
    else:
        print("Error: Could not make prediction. Please check your input text.")

if __name__ == "__main__":
    main()

