"""
Test cases for image encryption module
"""

import unittest
import numpy as np
import io
import base64
from PIL import Image
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from core.encryption import ImageEncryption


class TestImageEncryption(unittest.TestCase):
    """Test cases for image encryption and decryption"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.key = "test_encryption_key_123"
        self.encryptor = ImageEncryption(self.key)
        
        # Create test image
        self.test_image = self._create_test_image(64, 64)
        self.test_image_bytes = self._image_to_bytes(self.test_image)
    
    def _create_test_image(self, width, height):
        """Create a test image"""
        # Create a simple pattern
        img_array = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Add some patterns
        img_array[:height//2, :width//2, 0] = 255  # Red square
        img_array[height//2:, :width//2, 1] = 255  # Green square
        img_array[:height//2, width//2:, 2] = 255  # Blue square
        img_array[height//2:, width//2:, :] = 128  # Gray square
        
        return Image.fromarray(img_array)
    
    def _image_to_bytes(self, image):
        """Convert PIL image to bytes"""
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        return buffer.getvalue()
    
    def _bytes_to_image(self, image_bytes):
        """Convert bytes to PIL image"""
        return Image.open(io.BytesIO(image_bytes))
    
    def test_initialization(self):
        """Test encryption system initialization"""
        self.assertEqual(self.encryptor.key, self.key)
        self.assertIsNotNone(self.encryptor.chaos)
        self.assertIsNotNone(self.encryptor.dna_encoder)
    
    def test_image_padding(self):
        """Test image padding functionality"""
        # Test image that needs padding
        test_array = np.random.randint(0, 256, (30, 30, 3), dtype=np.uint8)
        padded, original_shape = self.encryptor._pad_image(test_array)
        
        # Check padding
        self.assertEqual(original_shape, (30, 30))
        self.assertEqual(padded.shape[0] % 4, 0)
        self.assertEqual(padded.shape[1] % 4, 0)
        
        # Test unpadding
        unpadded = self.encryptor._unpad_image(padded, original_shape)
        self.assertEqual(unpadded.shape[:2], original_shape)
        
        # Test image that doesn't need padding
        test_array_aligned = np.random.randint(0, 256, (32, 32, 3), dtype=np.uint8)
        padded_aligned, _ = self.encryptor._pad_image(test_array_aligned)
        np.testing.assert_array_equal(test_array_aligned, padded_aligned)
    
    def test_encryption_basic(self):
        """Test basic encryption functionality"""
        result = self.encryptor.encrypt_image(self.test_image_bytes)
        
        # Check result structure
        self.assertIsInstance(result, dict)
        self.assertTrue(result['success'])
        self.assertIn('encrypted_image', result)
        self.assertIn('original_shape', result)
        self.assertIn('key_hash', result)
        
        # Check encrypted image
        encrypted_bytes = base64.b64decode(result['encrypted_image'])
        encrypted_image = self._bytes_to_image(encrypted_bytes)
        
        # Encrypted image should be different from original
        encrypted_array = np.array(encrypted_image)
        original_array = np.array(self.test_image)
        
        # Resize if needed for comparison
        if encrypted_array.shape != original_array.shape:
            encrypted_image = encrypted_image.resize(self.test_image.size)
            encrypted_array = np.array(encrypted_image)
        
        self.assertFalse(np.array_equal(original_array, encrypted_array))
    
    def test_decryption_basic(self):
        """Test basic decryption functionality"""
        # First encrypt
        encrypted_result = self.encryptor.encrypt_image(self.test_image_bytes)
        self.assertTrue(encrypted_result['success'])
        
        # Then decrypt
        decrypted_result = self.encryptor.decrypt_image(encrypted_result)
        
        # Check result structure
        self.assertIsInstance(decrypted_result, dict)
        self.assertTrue(decrypted_result['success'])
        self.assertIn('decrypted_image', decrypted_result)
        
        # Check decrypted image
        decrypted_bytes = base64.b64decode(decrypted_result['decrypted_image'])
        decrypted_image = self._bytes_to_image(decrypted_bytes)
        
        # Compare with original
        decrypted_array = np.array(decrypted_image)
        original_array = np.array(self.test_image)
        
        # Images should be very similar (allowing for small compression differences)
        mse = np.mean((decrypted_array.astype(float) - original_array.astype(float)) ** 2)
        self.assertLess(mse, 10.0)  # Allow small differences due to compression
    
    def test_encryption_decryption_cycle(self):
        """Test complete encryption-decryption cycle"""
        # Test with different image sizes
        test_sizes = [(32, 32), (48, 48), (64, 64)]
        
        for width, height in test_sizes:
            with self.subTest(size=(width, height)):
                # Create test image
                test_img = self._create_test_image(width, height)
                test_bytes = self._image_to_bytes(test_img)
                
                # Encrypt
                encrypted = self.encryptor.encrypt_image(test_bytes)
                self.assertTrue(encrypted['success'])
                
                # Decrypt
                decrypted = self.encryptor.decrypt_image(encrypted)
                self.assertTrue(decrypted['success'])
                
                # Compare
                decrypted_img = self._bytes_to_image(base64.b64decode(decrypted['decrypted_image']))
                
                # Check size preservation
                self.assertEqual(decrypted_img.size, test_img.size)
    
    def test_different_keys(self):
        """Test that different keys produce different encrypted images"""
        encryptor1 = ImageEncryption("key1")
        encryptor2 = ImageEncryption("key2")
        
        # Encrypt same image with different keys
        result1 = encryptor1.encrypt_image(self.test_image_bytes)
        result2 = encryptor2.encrypt_image(self.test_image_bytes)
        
        self.assertTrue(result1['success'])
        self.assertTrue(result2['success'])
        
        # Encrypted images should be different
        self.assertNotEqual(result1['encrypted_image'], result2['encrypted_image'])
    
    def test_wrong_key_decryption(self):
        """Test decryption with wrong key"""
        # Encrypt with one key
        encrypted = self.encryptor.encrypt_image(self.test_image_bytes)
        self.assertTrue(encrypted['success'])
        
        # Try to decrypt with different key
        wrong_encryptor = ImageEncryption("wrong_key")
        decrypted = wrong_encryptor.decrypt_image(encrypted)
        
        # Decryption should succeed but produce different image
        self.assertTrue(decrypted['success'])
        
        # Compare with original
        decrypted_bytes = base64.b64decode(decrypted['decrypted_image'])
        decrypted_image = self._bytes_to_image(decrypted_bytes)
        decrypted_array = np.array(decrypted_image)
        original_array = np.array(self.test_image)
        
        # Should be significantly different
        mse = np.mean((decrypted_array.astype(float) - original_array.astype(float)) ** 2)
        self.assertGreater(mse, 100.0)  # Should be very different
    
    def test_grayscale_image(self):
        """Test encryption of grayscale images"""
        # Create grayscale test image
        gray_array = np.random.randint(0, 256, (64, 64), dtype=np.uint8)
        gray_image = Image.fromarray(gray_array, mode='L')
        gray_bytes = self._image_to_bytes(gray_image)
        
        # Encrypt (should convert to RGB internally)
        encrypted = self.encryptor.encrypt_image(gray_bytes)
        self.assertTrue(encrypted['success'])
        
        # Decrypt
        decrypted = self.encryptor.decrypt_image(encrypted)
        self.assertTrue(decrypted['success'])
    
    def test_error_handling(self):
        """Test error handling for invalid inputs"""
        # Test with invalid image data
        invalid_data = b"not an image"
        
        try:
            result = self.encryptor.encrypt_image(invalid_data)
            # Should either fail gracefully or raise exception
            if 'success' in result:
                self.assertFalse(result['success'])
        except Exception:
            # Exception is acceptable for invalid input
            pass


if __name__ == '__main__':
    unittest.main()
