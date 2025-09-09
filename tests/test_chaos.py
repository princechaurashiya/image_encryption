"""
Test cases for chaos generation module
"""

import unittest
import numpy as np
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from core.chaos import Chaos2DLCIC


class TestChaos2DLCIC(unittest.TestCase):
    """Test cases for 2D-LCIC chaotic map"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.key = "test_key_123"
        self.chaos = Chaos2DLCIC(self.key)
    
    def test_initialization(self):
        """Test chaos map initialization"""
        self.assertIsInstance(self.chaos.x0, float)
        self.assertIsInstance(self.chaos.y0, float)
        self.assertIsInstance(self.chaos.r1, float)
        self.assertIsInstance(self.chaos.r2, float)
        
        # Check parameter ranges
        self.assertGreaterEqual(self.chaos.x0, 0)
        self.assertLessEqual(self.chaos.x0, 1)
        self.assertGreaterEqual(self.chaos.y0, 0)
        self.assertLessEqual(self.chaos.y0, 1)
        self.assertGreaterEqual(self.chaos.r1, 3.5)
        self.assertLessEqual(self.chaos.r1, 4.0)
        self.assertGreaterEqual(self.chaos.r2, 3.5)
        self.assertLessEqual(self.chaos.r2, 4.0)
    
    def test_sequence_generation(self):
        """Test chaotic sequence generation"""
        length = 100
        x_seq, y_seq = self.chaos.generate_sequence(length)
        
        # Check sequence properties
        self.assertEqual(len(x_seq), length)
        self.assertEqual(len(y_seq), length)
        self.assertIsInstance(x_seq, np.ndarray)
        self.assertIsInstance(y_seq, np.ndarray)
        
        # Check that sequences are different
        self.assertFalse(np.array_equal(x_seq, y_seq))
        
        # Check that values are in reasonable range
        self.assertTrue(np.all(x_seq >= 0))
        self.assertTrue(np.all(x_seq <= 1))
        self.assertTrue(np.all(y_seq >= 0))
        self.assertTrue(np.all(y_seq <= 1))
    
    def test_integer_sequences(self):
        """Test integer sequence generation"""
        length = 50
        x_int, y_int = self.chaos.generate_integer_sequences(length, 256)
        
        # Check sequence properties
        self.assertEqual(len(x_int), length)
        self.assertEqual(len(y_int), length)
        self.assertEqual(x_int.dtype, np.uint8)
        self.assertEqual(y_int.dtype, np.uint8)
        
        # Check value ranges
        self.assertTrue(np.all(x_int >= 0))
        self.assertTrue(np.all(x_int < 256))
        self.assertTrue(np.all(y_int >= 0))
        self.assertTrue(np.all(y_int < 256))
    
    def test_image_sequences(self):
        """Test sequence generation for image encryption"""
        height, width = 32, 32
        sequences = self.chaos.generate_sequences_for_image(height, width)
        
        # Check that all required sequences are present
        required_keys = ['S', 'G', 'C', 'R']
        for key in required_keys:
            self.assertIn(key, sequences)
        
        total_pixels = height * width
        
        # Check sequence lengths
        self.assertEqual(len(sequences['S']), total_pixels)
        self.assertEqual(len(sequences['G']), total_pixels)
        self.assertEqual(len(sequences['C']), total_pixels)
        self.assertEqual(len(sequences['R']), total_pixels)
        
        # Check value ranges
        self.assertTrue(np.all(sequences['S'] >= 0))
        self.assertTrue(np.all(sequences['S'] < total_pixels))
        self.assertTrue(np.all(sequences['G'] >= 0))
        self.assertTrue(np.all(sequences['G'] < total_pixels))
        self.assertTrue(np.all(sequences['C'] >= 0))
        self.assertTrue(np.all(sequences['C'] < 8))
        self.assertTrue(np.all(sequences['R'] >= 0))
        self.assertTrue(np.all(sequences['R'] < 8))
    
    def test_reproducibility(self):
        """Test that same key produces same sequences"""
        chaos1 = Chaos2DLCIC(self.key)
        chaos2 = Chaos2DLCIC(self.key)
        
        # Generate sequences
        x1, y1 = chaos1.generate_sequence(50)
        x2, y2 = chaos2.generate_sequence(50)
        
        # Check that sequences are identical
        np.testing.assert_array_equal(x1, x2)
        np.testing.assert_array_equal(y1, y2)
    
    def test_different_keys(self):
        """Test that different keys produce different sequences"""
        chaos1 = Chaos2DLCIC("key1")
        chaos2 = Chaos2DLCIC("key2")
        
        # Generate sequences
        x1, y1 = chaos1.generate_sequence(50)
        x2, y2 = chaos2.generate_sequence(50)
        
        # Check that sequences are different
        self.assertFalse(np.array_equal(x1, x2))
        self.assertFalse(np.array_equal(y1, y2))


if __name__ == '__main__':
    unittest.main()
