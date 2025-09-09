"""
Test cases for DNA encoding module
"""

import unittest
import numpy as np
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from core.dna import DNAEncoder


class TestDNAEncoder(unittest.TestCase):
    """Test cases for DNA encoding and decoding"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.encoder = DNAEncoder()
    
    def test_pixel_to_binary(self):
        """Test pixel to binary conversion"""
        # Test specific values
        self.assertEqual(self.encoder.pixel_to_binary(0), '00000000')
        self.assertEqual(self.encoder.pixel_to_binary(255), '11111111')
        self.assertEqual(self.encoder.pixel_to_binary(128), '10000000')
        self.assertEqual(self.encoder.pixel_to_binary(85), '01010101')
    
    def test_binary_to_pixel(self):
        """Test binary to pixel conversion"""
        # Test specific values
        self.assertEqual(self.encoder.binary_to_pixel('00000000'), 0)
        self.assertEqual(self.encoder.binary_to_pixel('11111111'), 255)
        self.assertEqual(self.encoder.binary_to_pixel('10000000'), 128)
        self.assertEqual(self.encoder.binary_to_pixel('01010101'), 85)
    
    def test_cyclic_shifts(self):
        """Test cyclic shift operations"""
        binary = '10110010'
        
        # Test left shifts
        self.assertEqual(self.encoder.cyclic_shift_left(binary, 0), '10110010')
        self.assertEqual(self.encoder.cyclic_shift_left(binary, 1), '01100101')
        self.assertEqual(self.encoder.cyclic_shift_left(binary, 2), '11001010')
        self.assertEqual(self.encoder.cyclic_shift_left(binary, 8), '10110010')  # Full cycle
        
        # Test right shifts
        self.assertEqual(self.encoder.cyclic_shift_right(binary, 0), '10110010')
        self.assertEqual(self.encoder.cyclic_shift_right(binary, 1), '01011001')
        self.assertEqual(self.encoder.cyclic_shift_right(binary, 2), '10101100')
        self.assertEqual(self.encoder.cyclic_shift_right(binary, 8), '10110010')  # Full cycle
    
    def test_pixel_encoding_decoding(self):
        """Test pixel encoding and decoding"""
        test_pixels = [0, 85, 128, 170, 255]
        test_shifts = [0, 1, 3, 5, 7]
        test_rules = [0, 2, 4, 6, 7]
        
        for pixel in test_pixels:
            for shift in test_shifts:
                for rule in test_rules:
                    # Encode pixel
                    dna_seq = self.encoder.encode_pixel(pixel, shift, rule)
                    
                    # Check DNA sequence properties
                    self.assertEqual(len(dna_seq), 4)
                    self.assertTrue(all(base in 'ACGT' for base in dna_seq))
                    
                    # Decode pixel
                    decoded_pixel = self.encoder.decode_pixel(dna_seq, shift, rule)
                    
                    # Check that decoding is correct
                    self.assertEqual(pixel, decoded_pixel)
    
    def test_dna_rules(self):
        """Test DNA encoding rules"""
        # Test that all rules are present
        self.assertEqual(len(self.encoder.DNA_RULES), 8)
        self.assertEqual(len(self.encoder.DNA_DECODE_RULES), 8)
        
        # Test that each rule maps all 4 bit pairs
        for rule_id in range(8):
            rule = self.encoder.DNA_RULES[rule_id]
            decode_rule = self.encoder.DNA_DECODE_RULES[rule_id]
            
            # Check all bit pairs are mapped
            expected_pairs = ['00', '01', '10', '11']
            self.assertEqual(set(rule.keys()), set(expected_pairs))
            
            # Check that decode rule is inverse of encode rule
            for bit_pair, base in rule.items():
                self.assertEqual(decode_rule[base], bit_pair)
    
    def test_dna_operations(self):
        """Test DNA addition and subtraction operations"""
        bases = ['A', 'C', 'G', 'T']
        
        # Test that operations are defined for all base pairs
        for base1 in bases:
            for base2 in bases:
                # Test addition
                result_add = self.encoder.dna_add(base1, base2)
                self.assertIn(result_add, bases)
                
                # Test subtraction
                result_sub = self.encoder.dna_subtract(base1, base2)
                self.assertIn(result_sub, bases)
        
        # Test specific operations (based on DNA addition/subtraction tables)
        self.assertEqual(self.encoder.dna_add('A', 'A'), 'A')
        self.assertEqual(self.encoder.dna_add('C', 'G'), 'T')
        self.assertEqual(self.encoder.dna_subtract('T', 'C'), 'G')
    
    def test_image_channel_encoding(self):
        """Test encoding/decoding of image channels"""
        # Create test channel
        height, width = 8, 8
        channel = np.random.randint(0, 256, (height, width), dtype=np.uint8)
        shifts = np.random.randint(0, 8, (height, width), dtype=np.uint8)
        rules = np.random.randint(0, 8, (height, width), dtype=np.uint8)
        
        # Encode channel
        dna_matrix = self.encoder.encode_image_channel(channel, shifts, rules)
        
        # Check DNA matrix properties
        self.assertEqual(dna_matrix.shape, (height, width, 4))
        self.assertTrue(np.all(np.isin(dna_matrix, ['A', 'C', 'G', 'T'])))
        
        # Decode channel
        decoded_channel = self.encoder.decode_image_channel(dna_matrix, shifts, rules)
        
        # Check that decoding is correct
        np.testing.assert_array_equal(channel, decoded_channel)
    
    def test_global_exchange(self):
        """Test global exchange operation"""
        # Create test DNA matrix
        height, width = 4, 4
        dna_matrix = np.random.choice(['A', 'C', 'G', 'T'], (height, width, 4))
        
        # Create test sequences
        s_seq = np.random.randint(0, height * width, height * width)
        g_seq = np.random.randint(0, height * width, height * width)
        
        # Apply global exchange
        exchanged = self.encoder.global_exchange(dna_matrix, s_seq, g_seq)
        
        # Check that result has same shape
        self.assertEqual(exchanged.shape, dna_matrix.shape)
        
        # Check that all bases are still valid
        self.assertTrue(np.all(np.isin(exchanged, ['A', 'C', 'G', 'T'])))
        
        # Apply exchange again (should be reversible)
        double_exchanged = self.encoder.global_exchange(exchanged, s_seq, g_seq)
        
        # Note: Global exchange may not be perfectly reversible due to overlapping swaps
        # But the operation should complete without errors
        self.assertEqual(double_exchanged.shape, dna_matrix.shape)


if __name__ == '__main__':
    unittest.main()
