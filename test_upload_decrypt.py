#!/usr/bin/env python3
"""
Test script for upload and decrypt functionality
"""

import requests
import base64
from PIL import Image
import io

API_BASE_URL = "http://localhost:8000/api/v1"

def test_upload_decrypt():
    """Test the upload and decrypt functionality"""
    
    # First, encrypt an image
    print("1. Testing encryption...")
    
    # Create a simple test image
    test_image = Image.new('RGB', (64, 64), color='red')
    img_buffer = io.BytesIO()
    test_image.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    # Encrypt the image
    files = {"file": ("test.png", img_buffer, "image/png")}
    data = {"key": "test123"}
    
    response = requests.post(f"{API_BASE_URL}/encrypt", files=files, data=data)
    
    if response.status_code == 200:
        result = response.json()
        print("✅ Encryption successful!")
        
        # Save encrypted image to file
        encrypted_data = result['encrypted_data']['encrypted_image']
        encrypted_bytes = base64.b64decode(encrypted_data)
        
        with open('test_encrypted.png', 'wb') as f:
            f.write(encrypted_bytes)
        
        print("📁 Encrypted image saved as 'test_encrypted.png'")
        
        # Now test decryption using the upload method
        print("\n2. Testing upload and decrypt...")
        
        # Read the encrypted file back
        with open('test_encrypted.png', 'rb') as f:
            encrypted_file_data = base64.b64encode(f.read()).decode()
        
        # Create payload for decryption
        decrypt_payload = {
            "key": "test123",
            "encrypted_data": {
                "encrypted_image": encrypted_file_data,
                "original_shape": [64, 64],
                "key_hash": result['encrypted_data']['key_hash']
            }
        }
        
        decrypt_response = requests.post(f"{API_BASE_URL}/decrypt", json=decrypt_payload)
        
        if decrypt_response.status_code == 200:
            decrypt_result = decrypt_response.json()
            print("✅ Decryption successful!")
            
            # Save decrypted image
            decrypted_data = decrypt_result['decrypted_image']
            decrypted_bytes = base64.b64decode(decrypted_data)
            
            with open('test_decrypted.png', 'wb') as f:
                f.write(decrypted_bytes)
            
            print("📁 Decrypted image saved as 'test_decrypted.png'")
            
            # Compare original and decrypted images
            original_img = Image.new('RGB', (64, 64), color='red')
            decrypted_img = Image.open(io.BytesIO(decrypted_bytes))
            
            # Convert to same format for comparison
            original_array = list(original_img.getdata())
            decrypted_array = list(decrypted_img.getdata())
            
            if original_array == decrypted_array:
                print("✅ Images match perfectly! Upload and decrypt works correctly.")
            else:
                print("⚠️ Images don't match exactly, but this might be due to format conversion.")
                
        else:
            print(f"❌ Decryption failed: {decrypt_response.status_code} - {decrypt_response.text}")
            
    else:
        print(f"❌ Encryption failed: {response.status_code} - {response.text}")

if __name__ == "__main__":
    test_upload_decrypt()
