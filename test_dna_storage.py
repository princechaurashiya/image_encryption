#!/usr/bin/env python3

import numpy as np
from PIL import Image
import io
import pickle
import base64
from backend.core.dna import DNAEncoder
from backend.core.chaos import Chaos2DLCIC

def test_dna_storage_approach():
    """Test storing DNA matrices directly instead of converting to pixels"""
    
    # Create a simple test image
    test_img = np.array([
        [[255, 0, 0], [0, 255, 0]],
        [[0, 0, 255], [128, 128, 128]]
    ], dtype=np.uint8)
    
    print(f"Original image: {test_img.shape}")
    print(f"Original pixels:\n{test_img}")
    
    # Initialize components
    key = "test_key_123"
    chaos = Chaos2DLCIC(key)
    dna_encoder = DNAEncoder()
    
    # Generate sequences
    height, width = test_img.shape[:2]
    sequences = chaos.generate_sequences_for_image(height, width)
    
    s_seq = sequences['S'].reshape(height, width)
    g_seq = sequences['G'].reshape(height, width)
    c_seq = sequences['C'].reshape(height, width)
    r_seq = sequences['R'].reshape(height, width)
    
    print(f"\nSequences generated for {height}x{width}")
    
    # Encryption: Store DNA matrices directly
    print("\n" + "="*50)
    print("Encryption with DNA storage...")
    
    encrypted_dna_channels = []
    for channel_idx in range(3):
        channel = test_img[:, :, channel_idx]
        print(f"Processing channel {channel_idx}: {channel}")
        
        # Step 1: DNA Encoding
        dna_matrix = dna_encoder.encode_image_channel(channel, c_seq, r_seq)
        print(f"DNA matrix shape: {dna_matrix.shape}")
        
        # Step 2: Global Exchange
        exchanged_matrix = dna_encoder.global_exchange(dna_matrix, s_seq, g_seq)
        
        # Store the DNA matrix directly
        encrypted_dna_channels.append(exchanged_matrix)
    
    print("Encryption completed - DNA matrices stored")
    
    # Decryption: Work directly with DNA matrices
    print("\n" + "="*50)
    print("Decryption from DNA storage...")
    
    decrypted_channels = []
    for channel_idx in range(3):
        # Get the encrypted DNA matrix
        encrypted_dna_matrix = encrypted_dna_channels[channel_idx]
        
        # Step 1: Reverse Global Exchange
        unexchanged_matrix = dna_encoder.global_exchange(encrypted_dna_matrix, s_seq, g_seq)
        
        # Step 2: DNA Decoding
        original_channel = dna_encoder.decode_image_channel(unexchanged_matrix, c_seq, r_seq)
        print(f"Decrypted channel {channel_idx}: {original_channel}")
        
        decrypted_channels.append(original_channel)
    
    decrypted_img = np.stack(decrypted_channels, axis=2)
    print(f"Decrypted image:\n{decrypted_img}")
    
    if np.array_equal(test_img, decrypted_img):
        print("✅ SUCCESS: DNA storage approach works!")
        return True
    else:
        print("❌ FAILURE: DNA storage approach failed")
        print(f"Max difference: {np.max(np.abs(test_img.astype(int) - decrypted_img.astype(int)))}")
        return False

if __name__ == "__main__":
    test_dna_storage_approach()
