"""
Script to create sample images for testing
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os


def create_sample_images():
    """Create various sample images for testing"""
    
    # Create sample_images directory if it doesn't exist
    os.makedirs('sample_images', exist_ok=True)
    
    # 1. Simple pattern image
    def create_pattern_image():
        img_array = np.zeros((256, 256, 3), dtype=np.uint8)
        
        # Create checkerboard pattern
        for i in range(0, 256, 32):
            for j in range(0, 256, 32):
                if (i // 32 + j // 32) % 2 == 0:
                    img_array[i:i+32, j:j+32] = [255, 255, 255]
                else:
                    img_array[i:i+32, j:j+32] = [0, 0, 0]
        
        return Image.fromarray(img_array)
    
    # 2. Gradient image
    def create_gradient_image():
        img_array = np.zeros((256, 256, 3), dtype=np.uint8)
        
        for i in range(256):
            for j in range(256):
                img_array[i, j, 0] = i  # Red gradient
                img_array[i, j, 1] = j  # Green gradient
                img_array[i, j, 2] = (i + j) // 2  # Blue gradient
        
        return Image.fromarray(img_array)
    
    # 3. Geometric shapes
    def create_shapes_image():
        img = Image.new('RGB', (256, 256), 'white')
        draw = ImageDraw.Draw(img)
        
        # Draw various shapes
        draw.rectangle([50, 50, 100, 100], fill='red')
        draw.ellipse([150, 50, 200, 100], fill='blue')
        draw.polygon([(128, 150), (100, 200), (156, 200)], fill='green')
        draw.line([(0, 0), (256, 256)], fill='black', width=3)
        draw.line([(0, 256), (256, 0)], fill='black', width=3)
        
        return img
    
    # 4. Text image
    def create_text_image():
        img = Image.new('RGB', (256, 256), 'white')
        draw = ImageDraw.Draw(img)
        
        try:
            # Try to use a default font
            font = ImageFont.load_default()
        except:
            font = None
        
        # Draw text
        text = "DNA ENCRYPTION\nTEST IMAGE\n2024"
        draw.multiline_text((50, 100), text, fill='black', font=font, align='center')
        
        return img
    
    # 5. Random noise image
    def create_noise_image():
        img_array = np.random.randint(0, 256, (256, 256, 3), dtype=np.uint8)
        return Image.fromarray(img_array)
    
    # 6. Lena-like test image (simple version)
    def create_lena_like_image():
        img_array = np.zeros((256, 256, 3), dtype=np.uint8)
        
        # Create a simple face-like pattern
        # Background
        img_array[:, :] = [200, 180, 160]
        
        # Face oval
        center_x, center_y = 128, 128
        for i in range(256):
            for j in range(256):
                dist = ((i - center_y) ** 2 / 80**2 + (j - center_x) ** 2 / 60**2)
                if dist < 1:
                    img_array[i, j] = [220, 200, 180]
        
        # Eyes
        for eye_x in [100, 156]:
            for i in range(256):
                for j in range(256):
                    dist = ((i - 100) ** 2 + (j - eye_x) ** 2)
                    if dist < 100:
                        img_array[i, j] = [50, 50, 50]
        
        # Mouth
        for i in range(140, 160):
            for j in range(110, 146):
                if abs(j - 128) < 15:
                    img_array[i, j] = [100, 50, 50]
        
        return Image.fromarray(img_array)
    
    # Create all sample images
    images = {
        'pattern.png': create_pattern_image(),
        'gradient.png': create_gradient_image(),
        'shapes.png': create_shapes_image(),
        'text.png': create_text_image(),
        'noise.png': create_noise_image(),
        'lena_like.png': create_lena_like_image()
    }
    
    # Save images
    for filename, img in images.items():
        filepath = os.path.join('sample_images', filename)
        img.save(filepath)
        print(f"Created: {filepath}")
    
    print(f"\nCreated {len(images)} sample images in 'sample_images/' directory")


if __name__ == "__main__":
    create_sample_images()
