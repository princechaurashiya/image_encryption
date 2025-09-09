# 🧬 DNA-Based Image Encryption System

A complete Python implementation of DNA-based image encryption using 2D-LCIC chaotic maps with FastAPI backend and Streamlit frontend.

## ✨ Features

- **2D-LCIC Chaotic Map**: Generates pseudo-random sequences for encryption
- **DNA Encoding**: Converts image pixels to DNA bases (A, C, G, T) with cyclic shifts
- **Global Exchange**: Scrambles DNA sequences for enhanced security
- **Diffusion Process**: XOR operations with chaotic sequences
- **Security Metrics**: NPCR, UACI, entropy, and correlation analysis
- **Web Interface**: User-friendly Streamlit frontend
- **REST API**: FastAPI backend for encryption/decryption services

## 📁 Project Structure

```
prince_headech/
├── backend/                  # FastAPI backend
│   ├── core/                # Core encryption modules
│   │   ├── chaos.py         # 2D-LCIC chaotic map implementation
│   │   ├── dna.py           # DNA encoding/decoding functions
│   │   ├── encryption.py    # Main encryption/decryption logic
│   │   └── utils.py         # Utility functions and metrics
│   ├── api/
│   │   └── endpoints.py     # FastAPI endpoints
│   └── main.py              # FastAPI application entry point
├── frontend/
│   └── app.py               # Streamlit application
├── tests/                   # Unit tests
│   ├── test_chaos.py
│   ├── test_dna.py
│   └── test_encryption.py
├── sample_images/           # Test images
├── create_sample_images.py  # Script to create test images
├── run_tests.py            # Test runner script
├── start_system.py         # System startup script
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### Option 1: Automated Startup (Recommended)

```bash
# Install dependencies
pip3 install -r requirements.txt

# Start the complete system (backend + frontend)
python3 start_system.py

# Or run tests first
python3 start_system.py test
```

This will:
- Start the FastAPI backend on `http://localhost:8000`
- Start the Streamlit frontend on `http://localhost:8501`
- Open your browser automatically
- Create sample images for testing

### Option 2: Manual Setup

1. **Install Dependencies**
```bash
pip3 install -r requirements.txt
```

2. **Create Sample Images**
```bash
python3 create_sample_images.py
```

3. **Start Backend** (Terminal 1)
```bash
cd backend
python3 -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. **Start Frontend** (Terminal 2)
```bash
python3 -m streamlit run frontend/app.py --server.port 8501
```

5. **Open Browser**
- Frontend: `http://localhost:8501`
- API Docs: `http://localhost:8000/docs`

## 🧪 Testing

### Run All Tests
```bash
python3 run_tests.py
```

### Run Individual Test Modules
```bash
cd tests
python3 -m unittest test_chaos.py -v
python3 -m unittest test_dna.py -v
python3 -m unittest test_encryption.py -v
```

## 🌐 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Health check |
| `/api/v1/info` | GET | API information |
| `/api/v1/encrypt` | POST | Encrypt image file |
| `/api/v1/encrypt-base64` | POST | Encrypt base64 image |
| `/api/v1/decrypt` | POST | Decrypt encrypted image |
| `/api/v1/metrics` | POST | Calculate security metrics |
| `/api/v1/test` | POST | Test endpoint |

## 🔬 Algorithm Overview

### 1. Key Generation
- SHA-512 hash of user key generates initial parameters
- Parameters: x₀, y₀, r₁, r₂ for chaotic map

### 2. Chaos Generation (2D-LCIC)
```
x_{n+1} = r₁ × x_n × (1 - x_n) + (4 - r₁) × cos(π × x_n / 2) × y_n
y_{n+1} = r₂ × y_n × (1 - y_n) + (4 - r₂) × cos(π × y_n / 2) × x_n
```

### 3. DNA Encoding
- Convert pixels to 8-bit binary
- Apply cyclic shifts based on chaotic sequence C
- Map bit pairs to DNA bases using rules (0-7)
- 8 different DNA encoding rules available

### 4. Global Exchange
- Scramble DNA sequences using chaotic sequences S and G
- Exchange bases between different positions

### 5. Diffusion
- Apply DNA addition/subtraction with chaotic sequences
- Final encryption step for enhanced security

## 📊 Security Metrics

### NPCR (Number of Pixels Change Rate)
Measures the percentage of pixels that change between original and encrypted images.
**Target**: > 99%

### UACI (Unified Average Changing Intensity)
Measures the average intensity of changes between images.
**Target**: ~33%

### Information Entropy
Measures randomness in the encrypted image.
**Target**: Close to 8 (maximum for 8-bit images)

### Correlation Analysis
Measures pixel correlation in horizontal, vertical, and diagonal directions.
**Target**: Close to 0 for encrypted images

## 🎯 Usage Examples

### Web Interface
1. Open `http://localhost:8501`
2. Select "Encrypt Image" mode
3. Upload an image file
4. Enter encryption key
5. Click "Encrypt Image"
6. Download encrypted result

### API Usage
```python
import requests

# Encrypt image
with open('image.png', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/v1/encrypt',
        files={'file': f},
        data={'key': 'my_secret_key'}
    )

encrypted_data = response.json()['encrypted_data']

# Decrypt image
response = requests.post(
    'http://localhost:8000/api/v1/decrypt',
    json={
        'key': 'my_secret_key',
        'encrypted_data': encrypted_data
    }
)

decrypted_image = response.json()['decrypted_image']
```

## 🛠️ Development

### Project Commands
```bash
# Start only backend
python3 start_system.py backend

# Start only frontend
python3 start_system.py frontend

# Run comprehensive tests
python3 start_system.py test

# Create sample images
python3 create_sample_images.py
```

### Adding New Features
1. Core algorithms: Modify files in `backend/core/`
2. API endpoints: Add to `backend/api/endpoints.py`
3. Frontend features: Modify `frontend/app.py`
4. Tests: Add to appropriate test files in `tests/`

## 📋 Requirements

- Python 3.9+
- FastAPI 0.104.1
- Streamlit 1.28.1
- NumPy 1.24.3
- Pillow 10.1.0
- SciPy 1.11.4
- Other dependencies in `requirements.txt`

## 🔧 Troubleshooting

### Backend Won't Start
- Check if port 8000 is available
- Verify all dependencies are installed
- Check Python version (3.9+ required)

### Frontend Connection Issues
- Ensure backend is running on port 8000
- Check firewall settings
- Verify network connectivity

### Import Errors
- Ensure you're in the correct directory
- Check Python path settings
- Reinstall dependencies if needed

## 📈 Performance

- **Small images** (< 512x512): < 1 second
- **Medium images** (512x512 - 1024x1024): 1-5 seconds
- **Large images** (> 1024x1024): 5-15 seconds

Performance depends on image size and system specifications.

## 🔒 Security Notes

- Use strong encryption keys (> 12 characters)
- Keys are hashed using SHA-512
- Encrypted images are significantly different from originals
- Algorithm provides good resistance to statistical attacks

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Ensure all tests pass
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Run the test suite: `python3 run_tests.py`
3. Check API documentation: `http://localhost:8000/docs`
4. Review sample images and test results

---

**Built with ❤️ using FastAPI and Streamlit**
