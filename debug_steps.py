#!/usr/bin/env python3

import numpy as np
from PIL import Image
import io
from backend.core.encryption import ImageEncryption
from backend.core.dna import DNAEncoder
from backend.core.chaos import Chaos2DLCIC

def test_individual_steps():
    """Test each step individually to find the issue"""
    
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
    
    # Test just the DNA encoding/decoding step
    print("\n" + "="*50)
    print("Testing DNA encoding/decoding only...")
    
    channel = test_img[:, :, 0]  # Test red channel
    print(f"Original channel:\n{channel}")
    
    # Step 1: Encode
    dna_matrix = dna_encoder.encode_image_channel(channel, c_seq, r_seq)
    print(f"DNA matrix shape: {dna_matrix.shape}")
    
    # Step 2: Decode
    decoded_channel = dna_encoder.decode_image_channel(dna_matrix, c_seq, r_seq)
    print(f"Decoded channel:\n{decoded_channel}")
    
    if np.array_equal(channel, decoded_channel):
        print("✅ DNA encoding/decoding works correctly")
    else:
        print("❌ DNA encoding/decoding failed")
        print(f"Differences: {channel - decoded_channel}")
        return
    
    # Test DNA encoding + Global Exchange + Decoding
    print("\n" + "="*50)
    print("Testing DNA + Global Exchange...")
    
    # Step 1: Encode
    dna_matrix = dna_encoder.encode_image_channel(channel, c_seq, r_seq)
    
    # Step 2: Global Exchange
    exchanged_matrix = dna_encoder.global_exchange(dna_matrix, s_seq, g_seq)
    
    # Step 3: Reverse Global Exchange
    unexchanged_matrix = dna_encoder.global_exchange(exchanged_matrix, s_seq, g_seq)
    
    # Step 4: Decode
    decoded_channel = dna_encoder.decode_image_channel(unexchanged_matrix, c_seq, r_seq)
    
    if np.array_equal(channel, decoded_channel):
        print("✅ DNA + Global Exchange works correctly")
    else:
        print("❌ DNA + Global Exchange failed")
        print(f"Differences: {channel - decoded_channel}")
        return
    
    # Test the full encryption/decryption without diffusion
    print("\n" + "="*50)
    print("Testing full process without diffusion...")
    
    # Manual encryption without diffusion
    encrypted_channels = []
    for channel_idx in range(3):
        channel = test_img[:, :, channel_idx]
        
        # Step 1: DNA Encoding
        dna_matrix = dna_encoder.encode_image_channel(channel, c_seq, r_seq)
        
        # Step 2: Global Exchange
        exchanged_matrix = dna_encoder.global_exchange(dna_matrix, s_seq, g_seq)
        
        # Skip diffusion
        encrypted_channels.append(exchanged_matrix)
    
    # Convert back to image
    final_channels = []
    for dna_matrix in encrypted_channels:
        channel = dna_encoder.decode_image_channel(dna_matrix, c_seq, r_seq)
        final_channels.append(channel)
    
    encrypted_img = np.stack(final_channels, axis=2)
    print(f"Encrypted image (no diffusion):\n{encrypted_img}")
    
    # Manual decryption without diffusion
    decrypted_channels = []
    for channel_idx in range(3):
        channel = encrypted_img[:, :, channel_idx]
        
        # Step 1: DNA Encoding (reverse of final decode)
        dna_matrix = dna_encoder.encode_image_channel(channel, c_seq, r_seq)
        
        # Step 2: Reverse Global Exchange
        unexchanged_matrix = dna_encoder.global_exchange(dna_matrix, s_seq, g_seq)
        
        # Step 3: DNA Decoding
        original_channel = dna_encoder.decode_image_channel(unexchanged_matrix, c_seq, r_seq)
        
        decrypted_channels.append(original_channel)
    
    decrypted_img = np.stack(decrypted_channels, axis=2)
    print(f"Decrypted image (no diffusion):\n{decrypted_img}")
    
    if np.array_equal(test_img, decrypted_img):
        print("✅ Full process without diffusion works correctly")
    else:
        print("❌ Full process without diffusion failed")
        print(f"Max difference: {np.max(np.abs(test_img.astype(int) - decrypted_img.astype(int)))}")

if __name__ == "__main__":
    test_individual_steps()
