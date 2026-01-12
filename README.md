# Drug Review Text Classification
https://navathamarkeeri-drug-review-model-app-xctyxq.streamlit.app/

A machine learning project for classifying drug review effectiveness using LSNet and Transformer models.

## 📋 Project Overview

This project implements two deep learning models for text classification:
- **LSNet**: A lightweight CNN-based architecture adapted for text classification
- **Transformer**: A pre-trained DistilBERT model fine-tuned on drug reviews

The models classify drug reviews into effectiveness categories:
- Highly Effective
- Considerably Effective
- Moderately Effective
- Marginally Effective
- Ineffective

## 🚀 Quick Start

### Option 1: Automated Setup

Run the setup script:
```bash
python setup.py
```

### Option 2: Manual Setup

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Train Models

Open the Jupyter notebook and run all cells:
```bash
jupyter notebook image_classification_lsnet_transformers.ipynb
```

Or use the notebook in your preferred environment (VS Code, JupyterLab, etc.)

#### 3. Run the Web App

After training the models, launch the Streamlit app:

**Windows:**
```bash
run_app.bat
```

**Linux/Mac:**
```bash
chmod +x run_app.sh
./run_app.sh
```

**Or directly:**
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

#### 4. Command Line Predictions

You can also use the command-line script:

```bash
python predict.py "This medication worked great for me!"
python predict.py "This medication worked great!" --model transformer
```

## 📁 Project Structure

```
.
├── drugLibTrain_raw.tsv          # Training dataset
├── drugLibTest_raw.tsv           # Test dataset
├── image_classification_lsnet_transformers.ipynb  # Training notebook
├── app.py                        # Streamlit web application
├── predict.py                    # Command-line prediction script
├── setup.py                      # Setup script
├── requirements.txt              # Python dependencies
├── run_app.bat                   # Windows launcher
├── run_app.sh                    # Linux/Mac launcher
├── README.md                     # This file
├── .gitignore                    # Git ignore file
└── models/                       # Trained models (created after training)
    ├── lsnet_model.pth
    ├── transformer_model/
    ├── transformer_tokenizer/
    └── transformer_metadata.pth
```

## 🎯 Features

### Training Notebook
- Data loading and preprocessing
- Text cleaning and combination
- Vocabulary building
- Model architecture implementation
- Training and evaluation
- Visualization (training curves, confusion matrices)
- Model saving

### Web Application
- Interactive text input
- Real-time predictions
- Model comparison
- File upload support (TSV/CSV)
- Confidence scores
- Beautiful UI

### Command Line Tool
- Quick predictions from terminal
- Support for both models
- Easy integration into scripts

## 💻 Usage

### Using the Notebook

1. Open `image_classification_lsnet_transformers.ipynb`
2. Run cells sequentially
3. Models will be saved in the `models/` directory after training

### Using the Web App

1. **Manual Entry**: Enter review text in the text areas
2. **File Upload**: Upload a TSV/CSV file with review data
3. Select a model (LSNet or Transformer)
4. Click "Predict Effectiveness"
5. View predictions and confidence scores

### Example Review Text

```
I've been taking this medication for 3 months now and it has significantly 
improved my condition. The side effects were minimal - just some mild 
drowsiness in the first week. Overall, I'm very satisfied with the results.
```

## 📊 Model Performance

After training, you can compare:
- **Accuracy**: Overall classification accuracy
- **F1 Score**: Weighted F1 score
- **Confusion Matrix**: Per-class performance
- **Training Curves**: Loss and accuracy over epochs

## 🔧 Requirements

- Python 3.8+
- PyTorch 2.0+
- Transformers 4.30+
- Streamlit 1.28+
- See `requirements.txt` for full list

## 📝 Data Format

The datasets should be TSV files with the following columns:
- `benefitsReview`: Text describing benefits
- `sideEffectsReview`: Text describing side effects
- `commentsReview`: Additional comments
- `effectiveness`: Target label (Highly Effective, Considerably Effective, etc.)

## 🛠️ Customization

### Change Model Parameters

In the notebook, you can modify:
- `num_epochs_lsnet`: Training epochs for LSNet
- `num_epochs_transformer`: Training epochs for Transformer
- `batch_size`: Batch size for training
- `learning_rate`: Learning rates for each model

### Use Different Transformer Model

Change the model name in the notebook:
```python
model_name = "bert-base-uncased"  # or "roberta-base", etc.
```

## 📄 License

This project is for educational purposes.

## 🤝 Contributing

Feel free to submit issues or pull requests!

## 📧 Contact

For questions or issues, please open an issue on the repository.

---

**Note**: Make sure to train the models first before using the web app, as it requires the saved model files in the `models/` directory.

