"""
Utility functions for image encryption analysis and metrics
"""

import numpy as np
from PIL import Image
import io
import base64
from typing import Dict, Tuple, Any
from scipy.stats import entropy


class SecurityMetrics:
    """Calculate security metrics for encrypted images"""
    
    @staticmethod
    def calculate_npcr(original: np.ndarray, encrypted: np.ndarray) -> float:
        """
        Calculate Number of Pixels Change Rate (NPCR)
        
        Args:
            original: Original image array
            encrypted: Encrypted image array
            
        Returns:
            NPCR value as percentage
        """
        if original.shape != encrypted.shape:
            raise ValueError("Images must have the same dimensions")
        
        # Count different pixels
        different_pixels = np.sum(original != encrypted)
        total_pixels = original.size
        
        npcr = (different_pixels / total_pixels) * 100
        return npcr
    
    @staticmethod
    def calculate_uaci(original: np.ndarray, encrypted: np.ndarray) -> float:
        """
        Calculate Unified Average Changing Intensity (UACI)
        
        Args:
            original: Original image array
            encrypted: Encrypted image array
            
        Returns:
            UACI value as percentage
        """
        if original.shape != encrypted.shape:
            raise ValueError("Images must have the same dimensions")
        
        # Calculate absolute differences
        diff = np.abs(original.astype(np.float64) - encrypted.astype(np.float64))
        
        # UACI formula
        uaci = np.mean(diff) / 255.0 * 100
        return uaci
    
    @staticmethod
    def calculate_entropy(image: np.ndarray) -> float:
        """
        Calculate information entropy of image
        
        Args:
            image: Image array
            
        Returns:
            Entropy value
        """
        # Flatten image and calculate histogram
        flat_image = image.flatten()
        hist, _ = np.histogram(flat_image, bins=256, range=(0, 256))
        
        # Remove zero entries
        hist = hist[hist > 0]
        
        # Calculate probabilities
        probabilities = hist / np.sum(hist)
        
        # Calculate entropy
        return entropy(probabilities, base=2)
    
    @staticmethod
    def calculate_correlation(image: np.ndarray, direction: str = 'horizontal') -> float:
        """
        Calculate pixel correlation in specified direction
        
        Args:
            image: Image array
            direction: 'horizontal', 'vertical', or 'diagonal'
            
        Returns:
            Correlation coefficient
        """
        if len(image.shape) == 3:
            # Convert to grayscale for correlation analysis
            image = np.mean(image, axis=2)
        
        height, width = image.shape
        
        if direction == 'horizontal':
            x = image[:, :-1].flatten()
            y = image[:, 1:].flatten()
        elif direction == 'vertical':
            x = image[:-1, :].flatten()
            y = image[1:, :].flatten()
        elif direction == 'diagonal':
            x = image[:-1, :-1].flatten()
            y = image[1:, 1:].flatten()
        else:
            raise ValueError("Direction must be 'horizontal', 'vertical', or 'diagonal'")
        
        # Calculate correlation coefficient
        correlation = np.corrcoef(x, y)[0, 1]
        return correlation if not np.isnan(correlation) else 0.0
    
    @staticmethod
    def calculate_histogram_uniformity(image: np.ndarray) -> float:
        """
        Calculate histogram uniformity (chi-square test)
        
        Args:
            image: Image array
            
        Returns:
            Chi-square statistic
        """
        # Flatten image and calculate histogram
        flat_image = image.flatten()
        hist, _ = np.histogram(flat_image, bins=256, range=(0, 256))
        
        # Expected frequency for uniform distribution
        expected = len(flat_image) / 256
        
        # Chi-square statistic
        chi_square = np.sum((hist - expected) ** 2 / expected)
        return chi_square
    
    @classmethod
    def analyze_images(cls, original_data: bytes, encrypted_data: bytes) -> Dict[str, Any]:
        """
        Perform comprehensive security analysis
        
        Args:
            original_data: Original image as bytes
            encrypted_data: Encrypted image as bytes
            
        Returns:
            Dictionary containing all metrics
        """
        try:
            # Load images
            original_img = Image.open(io.BytesIO(original_data))
            encrypted_img = Image.open(io.BytesIO(encrypted_data))
            
            # Convert to arrays
            original_array = np.array(original_img)
            encrypted_array = np.array(encrypted_img)
            
            # Ensure same dimensions
            if original_array.shape != encrypted_array.shape:
                # Resize encrypted to match original
                encrypted_img = encrypted_img.resize(original_img.size)
                encrypted_array = np.array(encrypted_img)
            
            # Calculate metrics
            metrics = {
                'npcr': cls.calculate_npcr(original_array, encrypted_array),
                'uaci': cls.calculate_uaci(original_array, encrypted_array),
                'original_entropy': cls.calculate_entropy(original_array),
                'encrypted_entropy': cls.calculate_entropy(encrypted_array),
                'original_correlation': {
                    'horizontal': cls.calculate_correlation(original_array, 'horizontal'),
                    'vertical': cls.calculate_correlation(original_array, 'vertical'),
                    'diagonal': cls.calculate_correlation(original_array, 'diagonal')
                },
                'encrypted_correlation': {
                    'horizontal': cls.calculate_correlation(encrypted_array, 'horizontal'),
                    'vertical': cls.calculate_correlation(encrypted_array, 'vertical'),
                    'diagonal': cls.calculate_correlation(encrypted_array, 'diagonal')
                },
                'original_histogram_uniformity': cls.calculate_histogram_uniformity(original_array),
                'encrypted_histogram_uniformity': cls.calculate_histogram_uniformity(encrypted_array),
                'success': True
            }
            
            return metrics
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }


class ImageUtils:
    """Utility functions for image processing"""
    
    @staticmethod
    def bytes_to_base64(image_bytes: bytes) -> str:
        """Convert image bytes to base64 string"""
        return base64.b64encode(image_bytes).decode()
    
    @staticmethod
    def base64_to_bytes(base64_string: str) -> bytes:
        """Convert base64 string to image bytes"""
        return base64.b64decode(base64_string)
    
    @staticmethod
    def validate_image(image_data: bytes) -> bool:
        """Validate if bytes represent a valid image"""
        try:
            Image.open(io.BytesIO(image_data))
            return True
        except:
            return False
    
    @staticmethod
    def get_image_info(image_data: bytes) -> Dict[str, Any]:
        """Get basic information about an image"""
        try:
            img = Image.open(io.BytesIO(image_data))
            return {
                'width': img.width,
                'height': img.height,
                'mode': img.mode,
                'format': img.format,
                'size_bytes': len(image_data),
                'success': True
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def resize_image(image_data: bytes, max_size: Tuple[int, int] = (1024, 1024)) -> bytes:
        """Resize image if it's too large"""
        try:
            img = Image.open(io.BytesIO(image_data))
            
            # Check if resize is needed
            if img.width > max_size[0] or img.height > max_size[1]:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Convert back to bytes
            output = io.BytesIO()
            img.save(output, format='PNG')
            return output.getvalue()
            
        except Exception:
            return image_data  # Return original if resize fails


def test_metrics():
    """Test security metrics calculation"""
    # Create test images
    original = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    encrypted = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
    
    # Convert to bytes
    orig_pil = Image.fromarray(original)
    enc_pil = Image.fromarray(encrypted)
    
    orig_bytes = io.BytesIO()
    enc_bytes = io.BytesIO()
    
    orig_pil.save(orig_bytes, format='PNG')
    enc_pil.save(enc_bytes, format='PNG')
    
    orig_bytes = orig_bytes.getvalue()
    enc_bytes = enc_bytes.getvalue()
    
    # Calculate metrics
    metrics = SecurityMetrics.analyze_images(orig_bytes, enc_bytes)
    
    print("Security Metrics:")
    print(f"NPCR: {metrics['npcr']:.2f}%")
    print(f"UACI: {metrics['uaci']:.2f}%")
    print(f"Original Entropy: {metrics['original_entropy']:.4f}")
    print(f"Encrypted Entropy: {metrics['encrypted_entropy']:.4f}")
    print(f"Original Horizontal Correlation: {metrics['original_correlation']['horizontal']:.4f}")
    print(f"Encrypted Horizontal Correlation: {metrics['encrypted_correlation']['horizontal']:.4f}")


if __name__ == "__main__":
    test_metrics()
