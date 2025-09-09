"""
Main Image Encryption and Decryption Functions
Implements the complete DNA-based image encryption algorithm
"""

import numpy as np
from PIL import Image
import io
import base64
from typing import Tuple, Dict, Any

from .chaos import Chaos2DLCIC
from .dna import DNAEncoder


class ImageEncryption:
    """Main class for image encryption and decryption"""
    
    def __init__(self, key: str):
        """
        Initialize encryption system with key
        
        Args:
            key: Encryption key string
        """
        self.key = key
        self.chaos = Chaos2DLCIC(key)
        self.dna_encoder = DNAEncoder()
    
    def _pad_image(self, image: np.ndarray) -> Tuple[np.ndarray, Tuple[int, int]]:
        """
        Pad image to ensure dimensions are multiples of 4
        
        Args:
            image: Input image array
            
        Returns:
            Tuple of (padded_image, original_shape)
        """
        if len(image.shape) == 2:
            height, width = image.shape
            channels = 1
        else:
            height, width, channels = image.shape
        
        # Calculate padding needed
        pad_height = (4 - height % 4) % 4
        pad_width = (4 - width % 4) % 4
        
        if len(image.shape) == 2:
            padded = np.pad(image, ((0, pad_height), (0, pad_width)), mode='constant')
        else:
            padded = np.pad(image, ((0, pad_height), (0, pad_width), (0, 0)), mode='constant')
        
        return padded, (height, width)
    
    def _unpad_image(self, image: np.ndarray, original_shape: Tuple[int, int]) -> np.ndarray:
        """Remove padding from image"""
        height, width = original_shape
        if len(image.shape) == 2:
            return image[:height, :width]
        else:
            return image[:height, :width, :]
    
    def encrypt_image(self, image_data: bytes) -> Dict[str, Any]:
        """
        Encrypt image using DNA-based algorithm

        Args:
            image_data: Input image as bytes

        Returns:
            Dictionary containing encrypted image and metadata
        """
        try:
            # Load image
            image = Image.open(io.BytesIO(image_data))
            if image.mode != 'RGB':
                image = image.convert('RGB')

            img_array = np.array(image)
            original_shape = img_array.shape[:2]
            print(f"Original image shape: {img_array.shape}")

            # Pad image
            padded_img, orig_shape = self._pad_image(img_array)
            height, width = padded_img.shape[:2]
            print(f"Padded image shape: {padded_img.shape}")

            # Generate chaotic sequences
            sequences = self.chaos.generate_sequences_for_image(height, width)
            print(f"Generated sequences for {height}x{width} image")

            # Reshape sequences to match image dimensions
            s_seq = sequences['S'].reshape(height, width)
            g_seq = sequences['G'].reshape(height, width)
            c_seq = sequences['C'].reshape(height, width)
            r_seq = sequences['R'].reshape(height, width)

            # Process each channel
            encrypted_channels = []

            for channel_idx in range(3):  # RGB channels
                print(f"Processing channel {channel_idx}")
                channel = padded_img[:, :, channel_idx]

                # Step 1: DNA Encoding with cyclic shift
                dna_matrix = self.dna_encoder.encode_image_channel(channel, c_seq, r_seq)

                # Step 2: Global Exchange
                exchanged_matrix = self.dna_encoder.global_exchange(dna_matrix, s_seq, g_seq)

                # Step 3: Diffusion using chaotic sequences
                diffused_matrix = self._apply_diffusion(exchanged_matrix, sequences, channel_idx)

                encrypted_channels.append(diffused_matrix)

            print("Converting DNA back to image...")
            # Combine channels and convert back to image
            encrypted_img = self._dna_to_image(encrypted_channels, c_seq, r_seq)
            encrypted_img = self._unpad_image(encrypted_img, orig_shape)

            # Convert to bytes
            encrypted_pil = Image.fromarray(encrypted_img.astype(np.uint8))
            encrypted_bytes = io.BytesIO()
            encrypted_pil.save(encrypted_bytes, format='PNG')
            encrypted_bytes = encrypted_bytes.getvalue()

            print("Encryption completed successfully")
            return {
                'encrypted_image': base64.b64encode(encrypted_bytes).decode(),
                'original_shape': original_shape,
                'key_hash': hash(self.key),
                'success': True
            }

        except Exception as e:
            print(f"Encryption error: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e)
            }
    
    def decrypt_image(self, encrypted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decrypt image using reverse DNA-based algorithm

        Args:
            encrypted_data: Dictionary containing encrypted image data

        Returns:
            Dictionary containing decrypted image
        """
        try:
            # Decode encrypted image
            encrypted_bytes = base64.b64decode(encrypted_data['encrypted_image'])
            encrypted_img = Image.open(io.BytesIO(encrypted_bytes))
            encrypted_array = np.array(encrypted_img)

            # Pad image for processing
            padded_img, _ = self._pad_image(encrypted_array)
            height, width = padded_img.shape[:2]

            # Generate same chaotic sequences
            sequences = self.chaos.generate_sequences_for_image(height, width)

            # Reshape sequences
            s_seq = sequences['S'].reshape(height, width)
            g_seq = sequences['G'].reshape(height, width)
            c_seq = sequences['C'].reshape(height, width)
            r_seq = sequences['R'].reshape(height, width)

            # The encrypted image pixels are the result of:
            # 1. DNA encoding -> 2. Global exchange -> 3. Diffusion -> 4. DNA decoding to pixels
            # To decrypt, we need to reverse this step by step

            # The key insight: encrypted pixels = decode_image_channel(diffused_dna_matrices, c_seq, r_seq)
            # So: diffused_dna_matrices = encode_image_channel(encrypted_pixels, c_seq, r_seq)
            # This works because encode and decode are inverse operations with the same parameters

            # Step 1: Convert encrypted pixels back to diffused DNA matrices
            diffused_dna_channels = self._image_to_dna(padded_img, c_seq, r_seq)

            # Process each channel in reverse order of encryption
            decrypted_channels = []

            for channel_idx in range(3):
                # Start with the diffused DNA matrix (result of step 3 in encryption)
                diffused_matrix = diffused_dna_channels[channel_idx]

                # Step 2: Remove diffusion (reverse of _apply_diffusion)
                exchanged_matrix = self._remove_diffusion(diffused_matrix, sequences, channel_idx)

                # Step 3: Reverse global exchange (reverse of global_exchange)
                original_dna_matrix = self._reverse_global_exchange(exchanged_matrix, s_seq, g_seq)

                # Step 4: DNA Decoding to get original pixels (reverse of encode_image_channel)
                channel = self.dna_encoder.decode_image_channel(original_dna_matrix, c_seq, r_seq)

                decrypted_channels.append(channel)

            # Combine channels
            decrypted_img = np.stack(decrypted_channels, axis=2)
            decrypted_img = self._unpad_image(decrypted_img, encrypted_data['original_shape'])

            # Convert to bytes
            decrypted_pil = Image.fromarray(decrypted_img.astype(np.uint8))
            decrypted_bytes = io.BytesIO()
            decrypted_pil.save(decrypted_bytes, format='PNG')
            decrypted_bytes = decrypted_bytes.getvalue()

            return {
                'decrypted_image': base64.b64encode(decrypted_bytes).decode(),
                'success': True
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _apply_diffusion(self, dna_matrix: np.ndarray, sequences: Dict, channel_idx: int) -> np.ndarray:
        """Apply diffusion using chaotic sequences"""
        height, width, bases = dna_matrix.shape
        result = dna_matrix.copy()

        # Generate enough sequences for diffusion
        total_needed = height * width * 4  # 4 channels worth of data
        x_seq, y_seq = self.chaos.generate_sequence(total_needed)

        # Convert chaotic values to DNA bases for XOR-like operations
        for i in range(height):
            for j in range(width):
                pos = i * width + j

                # Use different offsets for each channel to avoid overlap
                x_offset = channel_idx * height * width + pos
                y_offset = channel_idx * height * width + pos

                # Ensure we don't go out of bounds
                if x_offset < len(x_seq) and y_offset < len(y_seq):
                    # Get chaotic values
                    x_val = int((x_seq[x_offset] * 1e6) % 4)
                    y_val = int((y_seq[y_offset] * 1e6) % 4)

                    # Apply DNA operations (simplified diffusion)
                    for k in range(bases):
                        if k % 2 == 0:
                            # Use DNA addition for even positions
                            chaos_base = ['A', 'C', 'G', 'T'][x_val]
                            result[i, j, k] = self.dna_encoder.dna_add(result[i, j, k], chaos_base)
                        else:
                            # Use DNA subtraction for odd positions
                            chaos_base = ['A', 'C', 'G', 'T'][y_val]
                            result[i, j, k] = self.dna_encoder.dna_subtract(result[i, j, k], chaos_base)

        return result
    
    def _remove_diffusion(self, dna_matrix: np.ndarray, sequences: Dict, channel_idx: int) -> np.ndarray:
        """Remove diffusion (reverse of _apply_diffusion)"""
        height, width, bases = dna_matrix.shape
        result = dna_matrix.copy()

        # Generate same sequences as in encryption
        total_needed = height * width * 4  # 4 channels worth of data
        x_seq, y_seq = self.chaos.generate_sequence(total_needed)

        for i in range(height):
            for j in range(width):
                pos = i * width + j

                # Use same offsets as in encryption
                x_offset = channel_idx * height * width + pos
                y_offset = channel_idx * height * width + pos

                # Ensure we don't go out of bounds
                if x_offset < len(x_seq) and y_offset < len(y_seq):
                    x_val = int((x_seq[x_offset] * 1e6) % 4)
                    y_val = int((y_seq[y_offset] * 1e6) % 4)

                    # Reverse DNA operations
                    for k in range(bases):
                        if k % 2 == 0:
                            # Reverse DNA addition with subtraction
                            chaos_base = ['A', 'C', 'G', 'T'][x_val]
                            result[i, j, k] = self.dna_encoder.dna_subtract(result[i, j, k], chaos_base)
                        else:
                            # Reverse DNA subtraction with addition
                            chaos_base = ['A', 'C', 'G', 'T'][y_val]
                            result[i, j, k] = self.dna_encoder.dna_add(result[i, j, k], chaos_base)

        return result
    
    def _reverse_global_exchange(self, dna_matrix: np.ndarray, s_seq: np.ndarray, g_seq: np.ndarray) -> np.ndarray:
        """Reverse global exchange operation"""
        # Global exchange is its own inverse when applied with same sequences
        return self.dna_encoder.global_exchange(dna_matrix, s_seq, g_seq)
    
    def _dna_to_image(self, dna_channels: list, c_seq: np.ndarray, r_seq: np.ndarray) -> np.ndarray:
        """Convert DNA matrices back to image"""
        channels = []
        for dna_matrix in dna_channels:
            channel = self.dna_encoder.decode_image_channel(dna_matrix, c_seq, r_seq)
            channels.append(channel)
        return np.stack(channels, axis=2)
    
    def _image_to_dna(self, image: np.ndarray, c_seq: np.ndarray, r_seq: np.ndarray) -> list:
        """Convert image to DNA matrices"""
        dna_channels = []
        for channel_idx in range(3):
            channel = image[:, :, channel_idx]
            dna_matrix = self.dna_encoder.encode_image_channel(channel, c_seq, r_seq)
            dna_channels.append(dna_matrix)
        return dna_channels


def test_encryption():
    """Test encryption/decryption"""
    # Create a simple test image
    test_img = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
    pil_img = Image.fromarray(test_img)
    
    # Convert to bytes
    img_bytes = io.BytesIO()
    pil_img.save(img_bytes, format='PNG')
    img_bytes = img_bytes.getvalue()
    
    # Test encryption
    encryptor = ImageEncryption("test_key_123")
    encrypted = encryptor.encrypt_image(img_bytes)
    
    print(f"Encryption successful: {encrypted['success']}")
    
    # Test decryption
    decrypted = encryptor.decrypt_image(encrypted)
    print(f"Decryption successful: {decrypted['success']}")


if __name__ == "__main__":
    test_encryption()
