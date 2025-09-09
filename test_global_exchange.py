#!/usr/bin/env python3

import numpy as np
from backend.core.dna import DNAEncoder
from backend.core.chaos import Chaos2DLCIC

def test_global_exchange_inverse():
    """Test if global exchange is truly its own inverse"""
    
    # Create a simple DNA matrix
    dna_matrix = np.array([
        [['A', 'C', 'G', 'T'], ['T', 'G', 'C', 'A']],
        [['G', 'T', 'A', 'C'], ['C', 'A', 'T', 'G']]
    ])
    
    print("Original DNA matrix:")
    print(dna_matrix)
    
    # Generate sequences
    key = "test_key_123"
    chaos = Chaos2DLCIC(key)
    dna_encoder = DNAEncoder()
    
    height, width = dna_matrix.shape[:2]
    sequences = chaos.generate_sequences_for_image(height, width)
    
    s_seq = sequences['S'].reshape(height, width)
    g_seq = sequences['G'].reshape(height, width)
    
    print(f"\nS sequence:\n{s_seq}")
    print(f"G sequence:\n{g_seq}")
    
    # Apply global exchange
    exchanged_matrix = dna_encoder.global_exchange(dna_matrix, s_seq, g_seq)
    print(f"\nAfter global exchange:")
    print(exchanged_matrix)
    
    # Apply global exchange again (should be inverse)
    double_exchanged_matrix = dna_encoder.global_exchange(exchanged_matrix, s_seq, g_seq)
    print(f"\nAfter double global exchange:")
    print(double_exchanged_matrix)
    
    # Check if we get back the original
    if np.array_equal(dna_matrix, double_exchanged_matrix):
        print("✅ Global exchange is its own inverse")
    else:
        print("❌ Global exchange is NOT its own inverse")
        
        # Show differences
        for i in range(height):
            for j in range(width):
                if not np.array_equal(dna_matrix[i, j], double_exchanged_matrix[i, j]):
                    print(f"Position ({i},{j}): {dna_matrix[i, j]} -> {double_exchanged_matrix[i, j]}")

def test_full_encode_decode_cycle():
    """Test the full encode->exchange->decode->encode->exchange->decode cycle"""
    
    # Original pixel values
    original_pixels = np.array([[255, 128], [64, 192]], dtype=np.uint8)
    print(f"Original pixels:\n{original_pixels}")
    
    # Initialize components
    key = "test_key_123"
    chaos = Chaos2DLCIC(key)
    dna_encoder = DNAEncoder()
    
    # Generate sequences
    height, width = original_pixels.shape
    sequences = chaos.generate_sequences_for_image(height, width)
    
    s_seq = sequences['S'].reshape(height, width)
    g_seq = sequences['G'].reshape(height, width)
    c_seq = sequences['C'].reshape(height, width)
    r_seq = sequences['R'].reshape(height, width)
    
    print("\n" + "="*50)
    print("Forward process (encryption):")
    
    # Step 1: Encode pixels to DNA
    dna_matrix1 = dna_encoder.encode_image_channel(original_pixels, c_seq, r_seq)
    print(f"Step 1 - DNA matrix:\n{dna_matrix1}")
    
    # Step 2: Global exchange
    exchanged_matrix = dna_encoder.global_exchange(dna_matrix1, s_seq, g_seq)
    print(f"Step 2 - Exchanged matrix:\n{exchanged_matrix}")
    
    # Step 3: Decode to pixels (encrypted pixels)
    encrypted_pixels = dna_encoder.decode_image_channel(exchanged_matrix, c_seq, r_seq)
    print(f"Step 3 - Encrypted pixels:\n{encrypted_pixels}")
    
    print("\n" + "="*50)
    print("Reverse process (decryption):")
    
    # Step 4: Encode encrypted pixels to DNA
    dna_matrix2 = dna_encoder.encode_image_channel(encrypted_pixels, c_seq, r_seq)
    print(f"Step 4 - DNA matrix from encrypted pixels:\n{dna_matrix2}")
    
    # Check if this matches the exchanged matrix
    if np.array_equal(exchanged_matrix, dna_matrix2):
        print("✅ Step 4: DNA encoding of encrypted pixels matches exchanged matrix")
    else:
        print("❌ Step 4: DNA encoding of encrypted pixels does NOT match exchanged matrix")
        print("This is the root cause of the decryption issue!")
        return
    
    # Step 5: Reverse global exchange
    unexchanged_matrix = dna_encoder.global_exchange(dna_matrix2, s_seq, g_seq)
    print(f"Step 5 - Unexchanged matrix:\n{unexchanged_matrix}")
    
    # Check if this matches the original DNA matrix
    if np.array_equal(dna_matrix1, unexchanged_matrix):
        print("✅ Step 5: Unexchanged matrix matches original DNA matrix")
    else:
        print("❌ Step 5: Unexchanged matrix does NOT match original DNA matrix")
    
    # Step 6: Decode to get original pixels
    decrypted_pixels = dna_encoder.decode_image_channel(unexchanged_matrix, c_seq, r_seq)
    print(f"Step 6 - Decrypted pixels:\n{decrypted_pixels}")
    
    if np.array_equal(original_pixels, decrypted_pixels):
        print("✅ SUCCESS: Full cycle works correctly")
    else:
        print("❌ FAILURE: Full cycle failed")

if __name__ == "__main__":
    test_global_exchange_inverse()
    print("\n" + "="*80)
    test_full_encode_decode_cycle()
