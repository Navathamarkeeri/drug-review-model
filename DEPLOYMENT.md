# 🚀 Deployment Guide

This guide covers deploying the Drug Review Classification application to various platforms.

## 📋 Pre-Deployment Checklist

Before deploying, ensure you have:

- [x] ✅ Trained models saved in `models/` directory
  - `models/lsnet_model.pth`
  - `models/transformer_model/` (directory with model files)
  - `models/transformer_tokenizer/` (directory with tokenizer files)
  - `models/transformer_metadata.pth`

- [x] ✅ All dependencies listed in `requirements.txt`
- [x] ✅ Tested the app locally (`streamlit run app.py`)
- [x] ✅ Verified models load correctly
- [x] ✅ Tested predictions with sample text

## 🌐 Deployment Options

### Option 1: Streamlit Cloud (Recommended - Easiest)

Streamlit Cloud is the easiest way to deploy Streamlit apps.

#### Steps:

1. **Push your code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Important**: Update `.gitignore` to include models for deployment:
   - Comment out or remove the lines that exclude `models/` and `*.pth` files
   - Or use Git LFS for large model files

3. **Deploy on Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file path: `app.py`
   - Click "Deploy"

4. **Configuration**:
   - The app will automatically use `requirements.txt`
   - Streamlit Cloud handles Python environment setup
   - Models will be loaded from the repository

#### Streamlit Cloud Requirements:
- Free tier available
- Automatic HTTPS
- Public URL provided
- Auto-updates on git push

---

### Option 2: Heroku

#### Prerequisites:
- Heroku account
- Heroku CLI installed

#### Steps:

1. **Create Procfile** (already created):
   ```
   web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
   ```

2. **Create setup.sh** (already created):
   ```bash
   mkdir -p ~/.streamlit/
   echo "\
   [server]\n\
   headless = true\n\
   port = \$PORT\n\
   enableCORS = false\n\
   " > ~/.streamlit/config.toml
   ```

3. **Deploy**:
   ```bash
   heroku login
   heroku create your-app-name
   git push heroku main
   heroku open
   ```

#### Heroku Considerations:
- Free tier discontinued (paid plans available)
- May need to use Git LFS for large model files
- Consider using Heroku Postgres if needed

---

### Option 3: Docker Deployment

#### Create Dockerfile:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health

ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### Build and Run:
```bash
docker build -t drug-review-classifier .
docker run -p 8501:8501 drug-review-classifier
```

#### Deploy to Cloud Platforms:
- **AWS**: Use ECS, EC2, or Elastic Beanstalk
- **Google Cloud**: Use Cloud Run or Compute Engine
- **Azure**: Use Container Instances or App Service
- **DigitalOcean**: Use App Platform or Droplets

---

### Option 4: Local Network Deployment

For internal/private deployment:

1. **Run on local network**:
   ```bash
   streamlit run app.py --server.address=0.0.0.0
   ```

2. **Access from other devices**:
   - Find your IP: `ipconfig` (Windows) or `ifconfig` (Linux/Mac)
   - Access via: `http://YOUR_IP:8501`

3. **Use reverse proxy** (nginx) for production:
   - Configure nginx to proxy to `localhost:8501`
   - Set up SSL certificates (Let's Encrypt)

---

## 📦 Model Files Handling

### Option A: Include in Repository (Small models)
- Update `.gitignore` to allow model files
- Commit models directly to Git
- **Warning**: Large files (>100MB) may cause issues

### Option B: Use Git LFS (Large models)
```bash
git lfs install
git lfs track "*.pth"
git lfs track "models/**"
git add .gitattributes
git add models/
git commit -m "Add models with LFS"
```

### Option C: External Storage
- Upload models to cloud storage (S3, GCS, Azure Blob)
- Download models on app startup
- Cache models locally

---

## 🔧 Environment Variables

Create a `.env` file (or set in deployment platform):

```env
# Optional: Model paths (if different from default)
LSNET_MODEL_PATH=models/lsnet_model.pth
TRANSFORMER_MODEL_PATH=models/transformer_model
TRANSFORMER_TOKENIZER_PATH=models/transformer_tokenizer

# Optional: App settings
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
```

---

## ✅ Post-Deployment Verification

After deployment, verify:

1. ✅ App loads without errors
2. ✅ Models load successfully
3. ✅ Predictions work correctly
4. ✅ Both LSNet and Transformer models function
5. ✅ File upload feature works
6. ✅ UI displays correctly
7. ✅ No console errors

---

## 🐛 Troubleshooting

### Models Not Found
- Check model paths are correct
- Verify models are included in deployment
- Check file permissions

### Memory Issues
- Use smaller batch sizes
- Consider model quantization
- Upgrade deployment plan (more RAM)

### Slow Loading
- Models are large; first load may be slow
- Consider lazy loading
- Use model caching

### Import Errors
- Verify all dependencies in `requirements.txt`
- Check Python version compatibility (3.8+)
- Ensure all packages are installed

---

## 📊 Performance Optimization

1. **Model Optimization**:
   - Use model quantization for faster inference
   - Consider using ONNX runtime
   - Implement model caching

2. **Streamlit Optimization**:
   - Use `@st.cache_resource` for models (already implemented)
   - Minimize re-computation
   - Optimize data loading

3. **Deployment Platform**:
   - Choose appropriate instance size
   - Enable CDN for static assets
   - Use load balancing for high traffic

---

## 🔒 Security Considerations

1. **Input Validation**: Already implemented in the app
2. **Rate Limiting**: Consider adding for public deployments
3. **Authentication**: Add if deploying sensitive data
4. **HTTPS**: Use HTTPS in production (automatic on Streamlit Cloud)
5. **Secrets**: Store API keys securely (use platform secrets management)

---

## 📝 Notes

- Models are large (~100-500MB each)
- First deployment may take 5-10 minutes
- Free tiers may have limitations
- Consider using model hosting services for very large models

---

## 🆘 Support

If you encounter issues:
1. Check logs in deployment platform
2. Test locally first
3. Verify all files are included
4. Check Python version compatibility

---

**Last Updated**: 2024
**Recommended Platform**: Streamlit Cloud (easiest and free)
