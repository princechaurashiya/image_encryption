"""
2D-LCIC (Logistic-Cosine-Iterative-Chaotic) Map Implementation
Based on the research paper for DNA-based image encryption
"""

import numpy as np
import hashlib
from typing import Tuple, List


class Chaos2DLCIC:
    """2D-LCIC Chaotic Map Generator"""
    
    def __init__(self, key: str):
        """
        Initialize the chaotic map with a key
        
        Args:
            key: String key for generating initial parameters
        """
        self.key = key
        self.x0, self.y0, self.r1, self.r2 = self._generate_initial_params()
    
    def _generate_initial_params(self) -> Tuple[float, float, float, float]:
        """
        Generate initial parameters from key using SHA-512
        
        Returns:
            Tuple of (x0, y0, r1, r2) initial parameters
        """
        # Generate SHA-512 hash
        hash_obj = hashlib.sha512(self.key.encode())
        hash_hex = hash_obj.hexdigest()
        
        # Convert hex to decimal values
        # Take different parts of hash for different parameters
        x0_hex = hash_hex[:16]  # First 16 chars
        y0_hex = hash_hex[16:32]  # Next 16 chars
        r1_hex = hash_hex[32:48]  # Next 16 chars
        r2_hex = hash_hex[48:64]  # Next 16 chars
        
        # Convert to float values in appropriate ranges
        x0 = (int(x0_hex, 16) % 1000000) / 1000000.0  # 0 to 1
        y0 = (int(y0_hex, 16) % 1000000) / 1000000.0  # 0 to 1
        r1 = 3.5 + (int(r1_hex, 16) % 500) / 1000.0   # 3.5 to 4.0
        r2 = 3.5 + (int(r2_hex, 16) % 500) / 1000.0   # 3.5 to 4.0
        
        return x0, y0, r1, r2
    
    def generate_sequence(self, length: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate chaotic sequences using 2D-LCIC map

        Args:
            length: Length of sequences to generate

        Returns:
            Tuple of (X_sequence, Y_sequence)
        """
        x_seq = np.zeros(length)
        y_seq = np.zeros(length)

        x, y = self.x0, self.y0

        for i in range(length):
            # 2D-LCIC equations with bounds checking
            try:
                x_new = self.r1 * x * (1 - x) + (4 - self.r1) * np.cos(np.pi * x / 2) * y
                y_new = self.r2 * y * (1 - y) + (4 - self.r2) * np.cos(np.pi * y / 2) * x

                # Handle overflow and NaN values
                if np.isnan(x_new) or np.isinf(x_new) or abs(x_new) > 1e10:
                    x_new = (x + 0.1) % 1.0
                if np.isnan(y_new) or np.isinf(y_new) or abs(y_new) > 1e10:
                    y_new = (y + 0.1) % 1.0

                # Keep values in reasonable range
                x_new = abs(x_new) % 1.0
                y_new = abs(y_new) % 1.0

            except (OverflowError, RuntimeWarning):
                # Fallback to simple logistic map
                x_new = self.r1 * x * (1 - x)
                y_new = self.r2 * y * (1 - y)
                x_new = abs(x_new) % 1.0
                y_new = abs(y_new) % 1.0

            x_seq[i] = x_new
            y_seq[i] = y_new

            x, y = x_new, y_new

        return x_seq, y_seq
    
    def generate_integer_sequences(self, length: int, mod_value: int = 256) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate integer sequences from chaotic values

        Args:
            length: Length of sequences
            mod_value: Modulo value for integer conversion

        Returns:
            Tuple of integer sequences
        """
        x_seq, y_seq = self.generate_sequence(length)

        # Convert to integers with safe handling
        x_int = np.zeros(length, dtype=np.uint8)
        y_int = np.zeros(length, dtype=np.uint8)

        for i in range(length):
            # Safe conversion to avoid overflow
            x_val = int((x_seq[i] * 1e6) % mod_value)
            y_val = int((y_seq[i] * 1e6) % mod_value)
            x_int[i] = max(0, min(255, x_val))
            y_int[i] = max(0, min(255, y_val))

        return x_int, y_int
    
    def generate_sequences_for_image(self, height: int, width: int) -> dict:
        """
        Generate all required sequences for image encryption

        Args:
            height: Image height
            width: Image width

        Returns:
            Dictionary containing all sequences (S, G, C, R)
        """
        total_pixels = height * width

        # Generate base sequences
        x_seq, y_seq = self.generate_sequence(total_pixels * 2)

        # Create different sequences from chaotic values with safe conversion
        s_seq = np.zeros(total_pixels, dtype=np.int32)
        g_seq = np.zeros(total_pixels, dtype=np.int32)
        c_seq = np.zeros(total_pixels, dtype=np.uint8)
        r_seq = np.zeros(total_pixels, dtype=np.uint8)

        for i in range(total_pixels):
            s_seq[i] = int((x_seq[i] * 1e6) % total_pixels)
            g_seq[i] = int((y_seq[i] * 1e6) % total_pixels)
            c_seq[i] = int((x_seq[i + total_pixels] * 1e6) % 8)
            r_seq[i] = int((y_seq[i + total_pixels] * 1e6) % 8)

        sequences = {
            'S': s_seq,
            'G': g_seq,
            'C': c_seq,
            'R': r_seq
        }

        return sequences


def test_chaos():
    """Test function for chaos generation"""
    chaos = Chaos2DLCIC("test_key_123")
    print(f"Initial parameters: x0={chaos.x0:.6f}, y0={chaos.y0:.6f}, r1={chaos.r1:.6f}, r2={chaos.r2:.6f}")
    
    # Test sequence generation
    x_seq, y_seq = chaos.generate_sequence(10)
    print(f"First 5 X values: {x_seq[:5]}")
    print(f"First 5 Y values: {y_seq[:5]}")
    
    # Test integer sequences
    x_int, y_int = chaos.generate_integer_sequences(10)
    print(f"Integer X: {x_int}")
    print(f"Integer Y: {y_int}")


if __name__ == "__main__":
    test_chaos()
