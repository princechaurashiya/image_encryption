"""
Script to run all tests and demonstrate the system
"""

import unittest
import sys
import os
import subprocess
import time
import requests
from PIL import Image
import io
import base64


def run_unit_tests():
    """Run all unit tests"""
    print("=" * 60)
    print("RUNNING UNIT TESTS")
    print("=" * 60)
    
    # Discover and run tests
    loader = unittest.TestLoader()
    suite = loader.discover('tests', pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


def test_backend_api():
    """Test the backend API"""
    print("\n" + "=" * 60)
    print("TESTING BACKEND API")
    print("=" * 60)
    
    api_url = "http://localhost:8000/api/v1"
    
    try:
        # Test health endpoint
        print("Testing health endpoint...")
        response = requests.get(f"{api_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check passed")
        else:
            print("❌ Health check failed")
            return False
        
        # Test info endpoint
        print("Testing info endpoint...")
        response = requests.get(f"{api_url}/info", timeout=5)
        if response.status_code == 200:
            print("✅ Info endpoint working")
        else:
            print("❌ Info endpoint failed")
        
        # Test encryption endpoint
        print("Testing test endpoint...")
        response = requests.post(f"{api_url}/test", timeout=30)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Test endpoint passed")
                print(f"   NPCR: {data.get('npcr', 0):.2f}%")
                print(f"   UACI: {data.get('uaci', 0):.2f}%")
            else:
                print("❌ Test endpoint failed")
                return False
        else:
            print("❌ Test endpoint failed")
            return False
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend API")
        print("   Please start the backend server first:")
        print("   cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        return False
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False


def test_image_encryption():
    """Test image encryption with sample images"""
    print("\n" + "=" * 60)
    print("TESTING IMAGE ENCRYPTION")
    print("=" * 60)
    
    # Add backend to path
    sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
    
    try:
        from core.encryption import ImageEncryption
        from core.utils import SecurityMetrics
        
        # Create test image if sample images don't exist
        if not os.path.exists('sample_images'):
            print("Creating sample images...")
            exec(open('create_sample_images.py').read())
        
        # Test with a sample image
        sample_path = 'sample_images/pattern.png'
        if os.path.exists(sample_path):
            print(f"Testing with {sample_path}...")
            
            # Load image
            with open(sample_path, 'rb') as f:
                image_data = f.read()
            
            # Test encryption
            encryptor = ImageEncryption("test_key_123")
            
            print("Encrypting image...")
            encrypted_result = encryptor.encrypt_image(image_data)
            
            if encrypted_result['success']:
                print("✅ Encryption successful")
                
                # Test decryption
                print("Decrypting image...")
                decrypted_result = encryptor.decrypt_image(encrypted_result)
                
                if decrypted_result['success']:
                    print("✅ Decryption successful")
                    
                    # Calculate metrics
                    print("Calculating security metrics...")
                    encrypted_bytes = base64.b64decode(encrypted_result['encrypted_image'])
                    metrics = SecurityMetrics.analyze_images(image_data, encrypted_bytes)
                    
                    if metrics['success']:
                        print("✅ Metrics calculation successful")
                        print(f"   NPCR: {metrics['npcr']:.2f}%")
                        print(f"   UACI: {metrics['uaci']:.2f}%")
                        print(f"   Original Entropy: {metrics['original_entropy']:.4f}")
                        print(f"   Encrypted Entropy: {metrics['encrypted_entropy']:.4f}")
                        
                        # Save results
                        encrypted_img = Image.open(io.BytesIO(encrypted_bytes))
                        encrypted_img.save('sample_images/encrypted_result.png')
                        
                        decrypted_bytes = base64.b64decode(decrypted_result['decrypted_image'])
                        decrypted_img = Image.open(io.BytesIO(decrypted_bytes))
                        decrypted_img.save('sample_images/decrypted_result.png')
                        
                        print("   Results saved to sample_images/")
                        
                        return True
                    else:
                        print("❌ Metrics calculation failed")
                else:
                    print("❌ Decryption failed")
            else:
                print("❌ Encryption failed")
        else:
            print(f"❌ Sample image not found: {sample_path}")
        
        return False
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Encryption test failed: {e}")
        return False


def main():
    """Main test runner"""
    print("DNA IMAGE ENCRYPTION SYSTEM - TEST SUITE")
    print("=" * 60)
    
    # Create sample images
    if not os.path.exists('sample_images'):
        print("Creating sample images...")
        try:
            exec(open('create_sample_images.py').read())
        except Exception as e:
            print(f"Failed to create sample images: {e}")
    
    # Run tests
    tests_passed = 0
    total_tests = 3
    
    # 1. Unit tests
    if run_unit_tests():
        tests_passed += 1
        print("✅ Unit tests passed")
    else:
        print("❌ Unit tests failed")
    
    # 2. Image encryption test
    if test_image_encryption():
        tests_passed += 1
        print("✅ Image encryption test passed")
    else:
        print("❌ Image encryption test failed")
    
    # 3. Backend API test (optional)
    if test_backend_api():
        tests_passed += 1
        print("✅ Backend API test passed")
    else:
        print("❌ Backend API test failed (server may not be running)")
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! System is ready to use.")
    elif tests_passed >= 2:
        print("⚠️  Most tests passed. Check backend server for API tests.")
    else:
        print("❌ Multiple tests failed. Please check the implementation.")
    
    print("\nTo start the system:")
    print("1. Backend: cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000")
    print("2. Frontend: streamlit run frontend/app.py")


if __name__ == "__main__":
    main()
