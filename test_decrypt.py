#!/usr/bin/env python3

import numpy as np
from PIL import Image
import io
import base64
from backend.core.encryption import ImageEncryption

def test_encryption_decryption():
    """Test encryption and decryption to identify issues"""

    # Create a simple test image
    print("Creating test image...")
    test_img = np.array([
        [[255, 0, 0], [0, 255, 0], [0, 0, 255], [255, 255, 0]],
        [[255, 0, 255], [0, 255, 255], [128, 128, 128], [64, 64, 64]],
        [[192, 192, 192], [32, 32, 32], [96, 96, 96], [160, 160, 160]],
        [[224, 224, 224], [16, 16, 16], [48, 48, 48], [80, 80, 80]]
    ], dtype=np.uint8)

    print(f"Original image shape: {test_img.shape}")
    print(f"Original image sample values: {test_img[0, 0]}")

    # Convert to bytes
    pil_img = Image.fromarray(test_img)
    img_bytes = io.BytesIO()
    pil_img.save(img_bytes, format='PNG')
    img_bytes = img_bytes.getvalue()

    # Test encryption
    print("\nTesting encryption...")
    encryptor = ImageEncryption("test_key_123")
    encrypted_result = encryptor.encrypt_image(img_bytes)

    if not encrypted_result['success']:
        print(f"Encryption failed: {encrypted_result['error']}")
        return

    print("Encryption successful!")
    print(f"Original shape stored: {encrypted_result['original_shape']}")

    # Test decryption with SAME encryptor instance
    print("\nTesting decryption...")
    decrypted_result = encryptor.decrypt_image(encrypted_result)

    if not decrypted_result['success']:
        print(f"Decryption failed: {decrypted_result['error']}")
        return

    print("Decryption successful!")

    # Compare results
    decrypted_bytes = base64.b64decode(decrypted_result['decrypted_image'])
    decrypted_pil = Image.open(io.BytesIO(decrypted_bytes))
    decrypted_img = np.array(decrypted_pil)

    print(f"Decrypted image shape: {decrypted_img.shape}")
    print(f"Decrypted image sample values: {decrypted_img[0, 0]}")

    # Check if images match
    if np.array_equal(test_img, decrypted_img):
        print("✅ SUCCESS: Original and decrypted images match perfectly!")
    else:
        print("❌ FAILURE: Images do not match")
        print(f"Max difference: {np.max(np.abs(test_img.astype(int) - decrypted_img.astype(int)))}")
        print(f"Mean difference: {np.mean(np.abs(test_img.astype(int) - decrypted_img.astype(int)))}")

        # Show pixel-by-pixel comparison for small images
        if test_img.size < 100:
            print("\nPixel-by-pixel comparison:")
            for i in range(test_img.shape[0]):
                for j in range(test_img.shape[1]):
                    orig = test_img[i, j]
                    decr = decrypted_img[i, j]
                    if not np.array_equal(orig, decr):
                        print(f"Pixel ({i},{j}): Original {orig} -> Decrypted {decr}")

    # Test with NEW encryptor instance (different object, same key)
    print("\n" + "="*50)
    print("Testing with NEW encryptor instance...")
    new_encryptor = ImageEncryption("test_key_123")
    decrypted_result2 = new_encryptor.decrypt_image(encrypted_result)

    if not decrypted_result2['success']:
        print(f"Decryption with new instance failed: {decrypted_result2['error']}")
        return

    decrypted_bytes2 = base64.b64decode(decrypted_result2['decrypted_image'])
    decrypted_pil2 = Image.open(io.BytesIO(decrypted_bytes2))
    decrypted_img2 = np.array(decrypted_pil2)

    if np.array_equal(test_img, decrypted_img2):
        print("✅ SUCCESS: New instance decryption works!")
    else:
        print("❌ FAILURE: New instance decryption also fails")
        print(f"Max difference: {np.max(np.abs(test_img.astype(int) - decrypted_img2.astype(int)))}")

if __name__ == "__main__":
    test_encryption_decryption()
