"""
Streamlit Frontend for DNA Image Encryption
"""

import streamlit as st
import requests
import base64
import io
from PIL import Image
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import json
from datetime import datetime
import hashlib


# Configuration
API_BASE_URL = "http://localhost:8000/api/v1"

# Page configuration
st.set_page_config(
    page_title="DNA Image Encryption",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #ff7f0e;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .success-message {
        color: #28a745;
        font-weight: bold;
    }
    .error-message {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def image_to_base64(image):
    """Convert PIL image to base64 string"""
    buffer = io.BytesIO()
    image.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return img_str


def base64_to_image(base64_str):
    """Convert base64 string to PIL image"""
    img_data = base64.b64decode(base64_str)
    return Image.open(io.BytesIO(img_data))


def initialize_history():
    """Initialize history in session state"""
    if 'history' not in st.session_state:
        st.session_state['history'] = []


def add_to_history(operation_type, filename, key_hash, status, details=None):
    """Add operation to history"""
    initialize_history()

    history_entry = {
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'operation': operation_type,
        'filename': filename,
        'key_hash': key_hash[:8] + "...",  # Show only first 8 chars for security
        'status': status,
        'details': details or {}
    }

    st.session_state['history'].insert(0, history_entry)  # Add to beginning

    # Keep only last 50 entries
    if len(st.session_state['history']) > 50:
        st.session_state['history'] = st.session_state['history'][:50]


def hash_key(key):
    """Create a hash of the key for history tracking"""
    return hashlib.sha256(key.encode()).hexdigest()


def decrypt_uploaded_image(encrypted_file, key):
    """Decrypt an uploaded encrypted image file"""
    try:
        # Convert uploaded file to base64
        encrypted_file.seek(0)
        encrypted_image_data = base64.b64encode(encrypted_file.read()).decode()

        # Create payload for decryption
        payload = {
            "key": key,
            "encrypted_data": {
                "encrypted_image": encrypted_image_data,
                "original_shape": [256, 256],  # Default shape, will be adjusted by backend
                "key_hash": hash_key(key)
            }
        }

        response = requests.post(f"{API_BASE_URL}/decrypt", json=payload)

        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": f"API Error: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def encrypt_image(image_file, key):
    """Encrypt image using API"""
    try:
        # Reset file pointer to beginning
        image_file.seek(0)

        # Determine content type based on file name
        content_type = "image/png"
        if hasattr(image_file, 'name') and image_file.name:
            if image_file.name.lower().endswith(('.jpg', '.jpeg')):
                content_type = "image/jpeg"
            elif image_file.name.lower().endswith('.gif'):
                content_type = "image/gif"
            elif image_file.name.lower().endswith('.bmp'):
                content_type = "image/bmp"
            elif image_file.name.lower().endswith('.tiff'):
                content_type = "image/tiff"

        files = {"file": (image_file.name, image_file, content_type)}
        data = {"key": key}

        response = requests.post(f"{API_BASE_URL}/encrypt", files=files, data=data)

        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": f"API Error: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def decrypt_image(encrypted_data, key):
    """Decrypt image using API"""
    try:
        payload = {
            "key": key,
            "encrypted_data": encrypted_data
        }

        response = requests.post(f"{API_BASE_URL}/decrypt", json=payload)

        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": f"API Error: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def calculate_metrics(original_img, encrypted_img):
    """Calculate security metrics using API"""
    try:
        payload = {
            "original_image": image_to_base64(original_img),
            "encrypted_image": image_to_base64(encrypted_img)
        }
        
        response = requests.post(f"{API_BASE_URL}/metrics", json=payload)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"success": False, "error": f"API Error: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def display_metrics(metrics_data):
    """Display security metrics in a nice format"""
    if not metrics_data.get('success', False):
        st.error(f"Failed to calculate metrics: {metrics_data.get('error', 'Unknown error')}")
        return
    
    metrics = metrics_data['metrics']
    
    # Main metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("NPCR", f"{metrics['npcr']:.2f}%", help="Number of Pixels Change Rate")
    
    with col2:
        st.metric("UACI", f"{metrics['uaci']:.2f}%", help="Unified Average Changing Intensity")
    
    with col3:
        st.metric("Original Entropy", f"{metrics['original_entropy']:.4f}", help="Information Entropy")
    
    with col4:
        st.metric("Encrypted Entropy", f"{metrics['encrypted_entropy']:.4f}", help="Information Entropy")
    
    # Correlation analysis
    st.subheader("Correlation Analysis")
    
    correlation_data = {
        'Direction': ['Horizontal', 'Vertical', 'Diagonal'],
        'Original': [
            metrics['original_correlation']['horizontal'],
            metrics['original_correlation']['vertical'],
            metrics['original_correlation']['diagonal']
        ],
        'Encrypted': [
            metrics['encrypted_correlation']['horizontal'],
            metrics['encrypted_correlation']['vertical'],
            metrics['encrypted_correlation']['diagonal']
        ]
    }
    
    df = pd.DataFrame(correlation_data)
    
    fig = px.bar(df, x='Direction', y=['Original', 'Encrypted'], 
                 title='Pixel Correlation Comparison',
                 barmode='group')
    st.plotly_chart(fig, use_container_width=True)
    
    # Histogram uniformity
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Original Histogram χ²", f"{metrics['original_histogram_uniformity']:.2f}")
    with col2:
        st.metric("Encrypted Histogram χ²", f"{metrics['encrypted_histogram_uniformity']:.2f}")


def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🧬 DNA Image Encryption System</h1>', unsafe_allow_html=True)
    
    # Check API health
    if not check_api_health():
        st.error("⚠️ Backend API is not running. Please start the FastAPI server first.")
        st.code("cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        return
    
    st.success("✅ Backend API is running")
    
    # Sidebar
    st.sidebar.title("🔧 Controls")
    
    # Mode selection
    mode = st.sidebar.selectbox(
        "Select Mode",
        ["Encrypt Image", "Decrypt Image", "Upload & Decrypt", "Security Analysis", "History"]
    )
    
    # Encryption key
    encryption_key = st.sidebar.text_input(
        "Encryption Key",
        value="my_secret_key_123",
        type="password",
        help="Enter a strong encryption key"
    )
    
    if not encryption_key:
        st.warning("Please enter an encryption key")
        return
    
    # Main content based on mode
    if mode == "Encrypt Image":
        st.markdown('<h2 class="sub-header">🔒 Image Encryption</h2>', unsafe_allow_html=True)
        
        # File upload
        uploaded_file = st.file_uploader(
            "Choose an image file",
            type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
            help="Upload an image to encrypt"
        )
        
        if uploaded_file is not None:
            # Display original image
            original_image = Image.open(uploaded_file)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Original Image")
                st.image(original_image, caption="Original Image", use_column_width=True)
                
                # Image info
                st.info(f"Size: {original_image.size[0]}x{original_image.size[1]} pixels")
            
            # Encrypt button
            if st.button("🔒 Encrypt Image", type="primary"):
                with st.spinner("Encrypting image..."):
                    # Reset file pointer
                    uploaded_file.seek(0)
                    
                    # Encrypt image
                    result = encrypt_image(uploaded_file, encryption_key)

                    if result['success']:
                        # Store encrypted data in session state
                        st.session_state['encrypted_data'] = result['encrypted_data']

                        # Add to history
                        add_to_history(
                            "Encrypt",
                            uploaded_file.name,
                            hash_key(encryption_key),
                            "Success",
                            {"image_size": f"{original_image.size[0]}x{original_image.size[1]}"}
                        )

                        # Display encrypted image
                        encrypted_img = base64_to_image(result['encrypted_data']['encrypted_image'])

                        with col2:
                            st.subheader("Encrypted Image")
                            st.image(encrypted_img, caption="Encrypted Image", use_column_width=True)

                        st.success("✅ Image encrypted successfully!")

                        # Download button
                        encrypted_bytes = base64.b64decode(result['encrypted_data']['encrypted_image'])
                        st.download_button(
                            label="📥 Download Encrypted Image",
                            data=encrypted_bytes,
                            file_name="encrypted_image.png",
                            mime="image/png"
                        )

                    else:
                        # Add failed operation to history
                        add_to_history(
                            "Encrypt",
                            uploaded_file.name,
                            hash_key(encryption_key),
                            "Failed",
                            {"error": result.get('error', 'Unknown error')}
                        )
                        st.error(f"❌ Encryption failed: {result.get('error', 'Unknown error')}")
    
    elif mode == "Decrypt Image":
        st.markdown('<h2 class="sub-header">🔓 Image Decryption</h2>', unsafe_allow_html=True)
        
        # Check if we have encrypted data from previous encryption
        if 'encrypted_data' in st.session_state:
            st.info("Using encrypted data from previous encryption")
            
            if st.button("🔓 Decrypt Image", type="primary"):
                with st.spinner("Decrypting image..."):
                    result = decrypt_image(st.session_state['encrypted_data'], encryption_key)

                    if result['success']:
                        decrypted_img = base64_to_image(result['decrypted_image'])

                        # Add to history
                        add_to_history(
                            "Decrypt",
                            "session_encrypted_image",
                            hash_key(encryption_key),
                            "Success"
                        )

                        col1, col2 = st.columns(2)

                        with col1:
                            st.subheader("Encrypted Image")
                            encrypted_img = base64_to_image(st.session_state['encrypted_data']['encrypted_image'])
                            st.image(encrypted_img, caption="Encrypted Image", use_column_width=True)

                        with col2:
                            st.subheader("Decrypted Image")
                            st.image(decrypted_img, caption="Decrypted Image", use_column_width=True)

                        st.success("✅ Image decrypted successfully!")

                        # Download button
                        decrypted_bytes = base64.b64decode(result['decrypted_image'])
                        st.download_button(
                            label="📥 Download Decrypted Image",
                            data=decrypted_bytes,
                            file_name="decrypted_image.png",
                            mime="image/png"
                        )

                    else:
                        # Add failed operation to history
                        add_to_history(
                            "Decrypt",
                            "session_encrypted_image",
                            hash_key(encryption_key),
                            "Failed",
                            {"error": result.get('error', 'Unknown error')}
                        )
                        st.error(f"❌ Decryption failed: {result.get('error', 'Unknown error')}")
        else:
            st.warning("No encrypted data available. Please encrypt an image first.")

    elif mode == "Upload & Decrypt":
        st.markdown('<h2 class="sub-header">📤 Upload & Decrypt Image</h2>', unsafe_allow_html=True)
        st.info("Upload an encrypted image file to decrypt it")

        # File upload for encrypted image
        encrypted_file = st.file_uploader(
            "Choose an encrypted image file",
            type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
            help="Upload an encrypted image to decrypt",
            key="decrypt_upload"
        )

        if encrypted_file is not None:
            # Display encrypted image
            encrypted_image = Image.open(encrypted_file)

            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Encrypted Image")
                st.image(encrypted_image, caption="Encrypted Image", use_column_width=True)

                # Image info
                st.info(f"Size: {encrypted_image.size[0]}x{encrypted_image.size[1]} pixels")

            # Decrypt button
            if st.button("🔓 Decrypt Uploaded Image", type="primary"):
                with st.spinner("Decrypting uploaded image..."):
                    # Reset file pointer
                    encrypted_file.seek(0)

                    # Decrypt image
                    result = decrypt_uploaded_image(encrypted_file, encryption_key)

                    if result['success']:
                        # Add to history
                        add_to_history(
                            "Decrypt Upload",
                            encrypted_file.name,
                            hash_key(encryption_key),
                            "Success",
                            {"image_size": f"{encrypted_image.size[0]}x{encrypted_image.size[1]}"}
                        )

                        # Display decrypted image
                        decrypted_img = base64_to_image(result['decrypted_image'])

                        with col2:
                            st.subheader("Decrypted Image")
                            st.image(decrypted_img, caption="Decrypted Image", use_column_width=True)

                        st.success("✅ Image decrypted successfully!")

                        # Download button
                        decrypted_bytes = base64.b64decode(result['decrypted_image'])
                        st.download_button(
                            label="📥 Download Decrypted Image",
                            data=decrypted_bytes,
                            file_name="decrypted_image.png",
                            mime="image/png"
                        )

                    else:
                        # Add failed operation to history
                        add_to_history(
                            "Decrypt Upload",
                            encrypted_file.name,
                            hash_key(encryption_key),
                            "Failed",
                            {"error": result.get('error', 'Unknown error')}
                        )
                        st.error(f"❌ Decryption failed: {result.get('error', 'Unknown error')}")

    elif mode == "Security Analysis":
        st.markdown('<h2 class="sub-header">📊 Security Analysis</h2>', unsafe_allow_html=True)
        
        # File uploads for comparison
        col1, col2 = st.columns(2)
        
        with col1:
            original_file = st.file_uploader(
                "Original Image",
                type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
                key="original"
            )
        
        with col2:
            encrypted_file = st.file_uploader(
                "Encrypted Image",
                type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
                key="encrypted"
            )
        
        if original_file is not None and encrypted_file is not None:
            original_img = Image.open(original_file)
            encrypted_img = Image.open(encrypted_file)
            
            # Display images
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Original Image")
                st.image(original_img, caption="Original", use_column_width=True)
            
            with col2:
                st.subheader("Encrypted Image")
                st.image(encrypted_img, caption="Encrypted", use_column_width=True)
            
            # Calculate metrics button
            if st.button("📊 Calculate Security Metrics", type="primary"):
                with st.spinner("Calculating security metrics..."):
                    metrics_result = calculate_metrics(original_img, encrypted_img)
                    
                    if metrics_result['success']:
                        st.success("✅ Metrics calculated successfully!")
                        display_metrics(metrics_result)
                    else:
                        st.error(f"❌ Failed to calculate metrics: {metrics_result.get('error', 'Unknown error')}")

    elif mode == "History":
        st.markdown('<h2 class="sub-header">📜 Operation History</h2>', unsafe_allow_html=True)

        initialize_history()

        if not st.session_state['history']:
            st.info("No operations recorded yet. Start by encrypting or decrypting an image!")
        else:
            # History controls
            col1, col2, col3 = st.columns([2, 1, 1])

            with col1:
                st.write(f"**Total Operations:** {len(st.session_state['history'])}")

            with col2:
                if st.button("🗑️ Clear History"):
                    st.session_state['history'] = []
                    st.success("History cleared!")
                    st.rerun()

            with col3:
                # Export history as JSON
                if st.button("📥 Export History"):
                    history_json = json.dumps(st.session_state['history'], indent=2)
                    st.download_button(
                        label="Download History JSON",
                        data=history_json,
                        file_name=f"encryption_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )

            # Filter options
            st.subheader("Filters")
            col1, col2 = st.columns(2)

            with col1:
                operation_filter = st.selectbox(
                    "Filter by Operation",
                    ["All", "Encrypt", "Decrypt", "Decrypt Upload"],
                    key="op_filter"
                )

            with col2:
                status_filter = st.selectbox(
                    "Filter by Status",
                    ["All", "Success", "Failed"],
                    key="status_filter"
                )

            # Filter history
            filtered_history = st.session_state['history']

            if operation_filter != "All":
                filtered_history = [h for h in filtered_history if h['operation'] == operation_filter]

            if status_filter != "All":
                filtered_history = [h for h in filtered_history if h['status'] == status_filter]

            # Display history table
            if filtered_history:
                st.subheader(f"History ({len(filtered_history)} entries)")

                # Create DataFrame for better display
                history_df = pd.DataFrame(filtered_history)

                # Display as expandable entries
                for i, entry in enumerate(filtered_history):
                    status_emoji = "✅" if entry['status'] == "Success" else "❌"
                    operation_emoji = {
                        "Encrypt": "🔒",
                        "Decrypt": "🔓",
                        "Decrypt Upload": "📤"
                    }.get(entry['operation'], "🔧")

                    with st.expander(f"{status_emoji} {operation_emoji} {entry['operation']} - {entry['filename']} ({entry['timestamp']})"):
                        col1, col2 = st.columns(2)

                        with col1:
                            st.write(f"**Operation:** {entry['operation']}")
                            st.write(f"**Filename:** {entry['filename']}")
                            st.write(f"**Status:** {entry['status']}")

                        with col2:
                            st.write(f"**Timestamp:** {entry['timestamp']}")
                            st.write(f"**Key Hash:** {entry['key_hash']}")

                        if entry['details']:
                            st.write("**Details:**")
                            for key, value in entry['details'].items():
                                st.write(f"- {key}: {value}")
            else:
                st.info("No entries match the selected filters.")

    # Footer
    st.markdown("---")
    st.markdown(
        "**DNA Image Encryption System** - Built with FastAPI and Streamlit | "
        "Algorithm: 2D-LCIC Chaotic Map with DNA Encoding"
    )


if __name__ == "__main__":
    main()
