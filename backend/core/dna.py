"""
DNA Encoding and Decoding Functions
Implements DNA-based operations for image encryption
"""

import numpy as np
from typing import List, Tuple


class DNAEncoder:
    """DNA Encoding and Decoding Operations"""
    
    # DNA encoding rules (8 different rules as per paper)
    DNA_RULES = {
        0: {'00': 'A', '01': 'C', '10': 'G', '11': 'T'},
        1: {'00': 'A', '01': 'G', '10': 'C', '11': 'T'},
        2: {'00': 'C', '01': 'A', '10': 'T', '11': 'G'},
        3: {'00': 'C', '01': 'T', '10': 'A', '11': 'G'},
        4: {'00': 'G', '01': 'A', '10': 'T', '11': 'C'},
        5: {'00': 'G', '01': 'T', '10': 'A', '11': 'C'},
        6: {'00': 'T', '01': 'C', '10': 'G', '11': 'A'},
        7: {'00': 'T', '01': 'G', '10': 'C', '11': 'A'}
    }
    
    # Reverse mapping for decoding
    DNA_DECODE_RULES = {}
    for rule_id, rule in DNA_RULES.items():
        DNA_DECODE_RULES[rule_id] = {v: k for k, v in rule.items()}
    
    # DNA addition and subtraction tables
    DNA_ADD = {
        'A': {'A': 'A', 'C': 'C', 'G': 'G', 'T': 'T'},
        'C': {'A': 'C', 'C': 'G', 'G': 'T', 'T': 'A'},
        'G': {'A': 'G', 'C': 'T', 'G': 'A', 'T': 'C'},
        'T': {'A': 'T', 'C': 'A', 'G': 'C', 'T': 'G'}
    }
    
    DNA_SUB = {
        'A': {'A': 'A', 'C': 'T', 'G': 'G', 'T': 'C'},
        'C': {'A': 'C', 'C': 'A', 'G': 'T', 'T': 'G'},
        'G': {'A': 'G', 'C': 'C', 'G': 'A', 'T': 'T'},
        'T': {'A': 'T', 'C': 'G', 'G': 'C', 'T': 'A'}
    }
    
    @staticmethod
    def pixel_to_binary(pixel_value: int) -> str:
        """Convert pixel value to 8-bit binary string"""
        return format(pixel_value, '08b')
    
    @staticmethod
    def binary_to_pixel(binary_str: str) -> int:
        """Convert 8-bit binary string to pixel value"""
        return int(binary_str, 2)
    
    @staticmethod
    def cyclic_shift_left(binary_str: str, shift: int) -> str:
        """Perform cyclic left shift on binary string"""
        shift = shift % len(binary_str)
        return binary_str[shift:] + binary_str[:shift]
    
    @staticmethod
    def cyclic_shift_right(binary_str: str, shift: int) -> str:
        """Perform cyclic right shift on binary string"""
        shift = shift % len(binary_str)
        return binary_str[-shift:] + binary_str[:-shift]
    
    @classmethod
    def encode_pixel(cls, pixel_value: int, shift: int, rule: int) -> str:
        """
        Encode a pixel value to DNA sequence
        
        Args:
            pixel_value: Pixel value (0-255)
            shift: Cyclic shift amount (0-7)
            rule: DNA encoding rule (0-7)
            
        Returns:
            DNA sequence string (4 bases)
        """
        # Convert to binary
        binary = cls.pixel_to_binary(pixel_value)
        
        # Apply cyclic shift
        shifted = cls.cyclic_shift_left(binary, shift)
        
        # Convert to DNA using rule
        dna_sequence = ""
        for i in range(0, 8, 2):
            bit_pair = shifted[i:i+2]
            dna_sequence += cls.DNA_RULES[rule][bit_pair]
        
        return dna_sequence
    
    @classmethod
    def decode_pixel(cls, dna_sequence: str, shift: int, rule: int) -> int:
        """
        Decode DNA sequence back to pixel value
        
        Args:
            dna_sequence: DNA sequence (4 bases)
            shift: Cyclic shift amount used in encoding
            rule: DNA encoding rule used
            
        Returns:
            Pixel value (0-255)
        """
        # Convert DNA to binary
        binary = ""
        for base in dna_sequence:
            binary += cls.DNA_DECODE_RULES[rule][base]
        
        # Reverse cyclic shift
        original_binary = cls.cyclic_shift_right(binary, shift)
        
        # Convert to pixel value
        return cls.binary_to_pixel(original_binary)
    
    @classmethod
    def encode_image_channel(cls, channel: np.ndarray, shifts: np.ndarray, rules: np.ndarray) -> np.ndarray:
        """
        Encode entire image channel to DNA
        
        Args:
            channel: 2D array of pixel values
            shifts: 2D array of shift values
            rules: 2D array of rule values
            
        Returns:
            3D array of DNA sequences (height, width, 4)
        """
        height, width = channel.shape
        dna_matrix = np.empty((height, width, 4), dtype='U1')
        
        for i in range(height):
            for j in range(width):
                dna_seq = cls.encode_pixel(channel[i, j], shifts[i, j], rules[i, j])
                for k, base in enumerate(dna_seq):
                    dna_matrix[i, j, k] = base
        
        return dna_matrix
    
    @classmethod
    def decode_image_channel(cls, dna_matrix: np.ndarray, shifts: np.ndarray, rules: np.ndarray) -> np.ndarray:
        """
        Decode DNA matrix back to image channel
        
        Args:
            dna_matrix: 3D array of DNA sequences
            shifts: 2D array of shift values
            rules: 2D array of rule values
            
        Returns:
            2D array of pixel values
        """
        height, width, _ = dna_matrix.shape
        channel = np.zeros((height, width), dtype=np.uint8)
        
        for i in range(height):
            for j in range(width):
                dna_seq = ''.join(dna_matrix[i, j, :])
                channel[i, j] = cls.decode_pixel(dna_seq, shifts[i, j], rules[i, j])
        
        return channel
    
    @classmethod
    def dna_add(cls, base1: str, base2: str) -> str:
        """DNA addition operation"""
        return cls.DNA_ADD[base1][base2]
    
    @classmethod
    def dna_subtract(cls, base1: str, base2: str) -> str:
        """DNA subtraction operation"""
        return cls.DNA_SUB[base1][base2]
    
    @classmethod
    def global_exchange(cls, dna_matrix: np.ndarray, s_seq: np.ndarray, g_seq: np.ndarray) -> np.ndarray:
        """
        Perform global exchange scrambling on DNA matrix using XOR-based operations
        This ensures the operation is its own inverse

        Args:
            dna_matrix: DNA matrix (height, width, 4)
            s_seq: S sequence for scrambling
            g_seq: G sequence for scrambling

        Returns:
            Scrambled DNA matrix
        """
        height, width, bases = dna_matrix.shape
        result = dna_matrix.copy()

        # Reshape sequences to match image dimensions
        s_matrix = s_seq.reshape(height, width)
        g_matrix = g_seq.reshape(height, width)

        # Apply XOR-based scrambling that is its own inverse
        for i in range(height):
            for j in range(width):
                # Get scrambling values
                s_val = s_matrix[i, j] % 4  # 0-3 for DNA bases
                g_val = g_matrix[i, j] % 4  # 0-3 for DNA bases

                # Apply XOR-like operations on DNA bases
                # This is reversible because XOR is its own inverse
                for k in range(bases):
                    original_base = result[i, j, k]

                    # Convert base to number for XOR operation
                    base_num = cls._base_to_num(original_base)

                    # Apply scrambling (XOR with sequences)
                    if k % 2 == 0:
                        scrambled_num = base_num ^ s_val
                    else:
                        scrambled_num = base_num ^ g_val

                    # Convert back to base
                    result[i, j, k] = cls._num_to_base(scrambled_num % 4)

        return result

    @classmethod
    def _base_to_num(cls, base: str) -> int:
        """Convert DNA base to number"""
        return {'A': 0, 'C': 1, 'G': 2, 'T': 3}[base]

    @classmethod
    def _num_to_base(cls, num: int) -> str:
        """Convert number to DNA base"""
        return ['A', 'C', 'G', 'T'][num]


def test_dna_encoding():
    """Test DNA encoding functions"""
    encoder = DNAEncoder()
    
    # Test pixel encoding/decoding
    pixel = 128
    shift = 3
    rule = 2
    
    dna_seq = encoder.encode_pixel(pixel, shift, rule)
    decoded_pixel = encoder.decode_pixel(dna_seq, shift, rule)
    
    print(f"Original pixel: {pixel}")
    print(f"DNA sequence: {dna_seq}")
    print(f"Decoded pixel: {decoded_pixel}")
    print(f"Encoding/Decoding successful: {pixel == decoded_pixel}")


if __name__ == "__main__":
    test_dna_encoding()
