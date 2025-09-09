"""
FastAPI endpoints for image encryption/decryption
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, Optional
import io
import base64

from core.encryption import ImageEncryption
from core.utils import SecurityMetrics, ImageUtils


router = APIRouter()


class EncryptionRequest(BaseModel):
    """Request model for encryption"""
    key: str
    image_data: str  # base64 encoded image


class DecryptionRequest(BaseModel):
    """Request model for decryption"""
    key: str
    encrypted_data: Dict[str, Any]


class MetricsRequest(BaseModel):
    """Request model for metrics calculation"""
    original_image: str  # base64 encoded
    encrypted_image: str  # base64 encoded


@router.post("/encrypt")
async def encrypt_image(file: UploadFile = File(...), key: str = Form(...)):
    """
    Encrypt an uploaded image

    Args:
        file: Image file to encrypt
        key: Encryption key

    Returns:
        JSON response with encrypted image data
    """
    try:
        print(f"Received file: {file.filename}, content_type: {file.content_type}")

        # Validate file type - check both content type and file extension
        is_valid_content_type = file.content_type and file.content_type.startswith('image/')
        is_valid_extension = False

        if file.filename:
            valid_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp')
            is_valid_extension = file.filename.lower().endswith(valid_extensions)

        if not is_valid_content_type and not is_valid_extension:
            raise HTTPException(status_code=400, detail="File must be an image (PNG, JPG, GIF, BMP, TIFF, WEBP)")

        # Read file data
        image_data = await file.read()
        print(f"Image data size: {len(image_data)} bytes")

        # Validate image
        if not ImageUtils.validate_image(image_data):
            raise HTTPException(status_code=400, detail="Invalid image file")

        # Get image info
        img_info = ImageUtils.get_image_info(image_data)
        print(f"Image info: {img_info}")

        # Resize if too large (optional)
        if img_info.get('success', False) and img_info.get('width', 0) > 1024 or img_info.get('height', 0) > 1024:
            print("Resizing large image...")
            image_data = ImageUtils.resize_image(image_data, (1024, 1024))

        # Encrypt image
        print("Starting encryption...")
        encryptor = ImageEncryption(key)
        result = encryptor.encrypt_image(image_data)
        print(f"Encryption result: success={result.get('success', False)}")

        if result.get('success', False):
            return JSONResponse(content={
                "success": True,
                "encrypted_data": result,
                "original_info": img_info,
                "message": "Image encrypted successfully"
            })
        else:
            error_msg = result.get('error', 'Unknown encryption error')
            raise HTTPException(status_code=500, detail=f"Encryption failed: {error_msg}")

    except HTTPException:
        raise
    except Exception as e:
        print(f"Encryption error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Encryption error: {str(e)}")


@router.post("/decrypt")
async def decrypt_image(request: DecryptionRequest):
    """
    Decrypt an encrypted image
    
    Args:
        request: Decryption request with key and encrypted data
        
    Returns:
        JSON response with decrypted image
    """
    try:
        # Decrypt image
        encryptor = ImageEncryption(request.key)
        result = encryptor.decrypt_image(request.encrypted_data)
        
        if result['success']:
            return JSONResponse(content={
                "success": True,
                "decrypted_image": result['decrypted_image'],
                "message": "Image decrypted successfully"
            })
        else:
            raise HTTPException(status_code=400, detail=f"Decryption failed: {result.get('error', 'Unknown error')}")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Decryption error: {str(e)}")


@router.post("/encrypt-base64")
async def encrypt_image_base64(request: EncryptionRequest):
    """
    Encrypt a base64 encoded image
    
    Args:
        request: Encryption request with key and base64 image
        
    Returns:
        JSON response with encrypted image data
    """
    try:
        # Decode base64 image
        image_data = base64.b64decode(request.image_data)
        
        # Validate image
        if not ImageUtils.validate_image(image_data):
            raise HTTPException(status_code=400, detail="Invalid image data")
        
        # Encrypt image
        encryptor = ImageEncryption(request.key)
        result = encryptor.encrypt_image(image_data)
        
        if result['success']:
            return JSONResponse(content={
                "success": True,
                "encrypted_data": result,
                "message": "Image encrypted successfully"
            })
        else:
            raise HTTPException(status_code=500, detail="Encryption failed")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Encryption error: {str(e)}")


@router.post("/metrics")
async def calculate_metrics(request: MetricsRequest):
    """
    Calculate security metrics for original and encrypted images
    
    Args:
        request: Metrics request with original and encrypted images
        
    Returns:
        JSON response with security metrics
    """
    try:
        # Decode base64 images
        original_data = base64.b64decode(request.original_image)
        encrypted_data = base64.b64decode(request.encrypted_image)
        
        # Validate images
        if not ImageUtils.validate_image(original_data):
            raise HTTPException(status_code=400, detail="Invalid original image data")
        
        if not ImageUtils.validate_image(encrypted_data):
            raise HTTPException(status_code=400, detail="Invalid encrypted image data")
        
        # Calculate metrics
        metrics = SecurityMetrics.analyze_images(original_data, encrypted_data)
        
        if metrics['success']:
            return JSONResponse(content={
                "success": True,
                "metrics": metrics,
                "message": "Metrics calculated successfully"
            })
        else:
            raise HTTPException(status_code=500, detail=f"Metrics calculation failed: {metrics.get('error', 'Unknown error')}")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Metrics calculation error: {str(e)}")


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return JSONResponse(content={
        "status": "healthy",
        "message": "DNA Image Encryption API is running"
    })


@router.get("/info")
async def get_api_info():
    """Get API information"""
    return JSONResponse(content={
        "name": "DNA Image Encryption API",
        "version": "1.0.0",
        "description": "API for DNA-based image encryption using 2D-LCIC chaotic maps",
        "endpoints": {
            "/encrypt": "Encrypt image file (multipart/form-data)",
            "/encrypt-base64": "Encrypt base64 encoded image",
            "/decrypt": "Decrypt encrypted image",
            "/metrics": "Calculate security metrics",
            "/health": "Health check",
            "/info": "API information"
        },
        "algorithms": {
            "chaos_map": "2D-LCIC (Logistic-Cosine-Iterative-Chaotic)",
            "dna_encoding": "8 DNA encoding rules with cyclic shifts",
            "scrambling": "Global exchange based on chaotic sequences",
            "diffusion": "DNA addition/subtraction with chaotic sequences"
        }
    })


# Test endpoint for development
@router.post("/test")
async def test_encryption():
    """Test endpoint for development"""
    try:
        import numpy as np
        from PIL import Image
        
        # Create a test image
        test_img = np.random.randint(0, 256, (64, 64, 3), dtype=np.uint8)
        pil_img = Image.fromarray(test_img)
        
        # Convert to bytes
        img_bytes = io.BytesIO()
        pil_img.save(img_bytes, format='PNG')
        img_data = img_bytes.getvalue()
        
        # Test encryption
        encryptor = ImageEncryption("test_key_123")
        encrypted = encryptor.encrypt_image(img_data)
        
        # Test decryption
        decrypted = encryptor.decrypt_image(encrypted)
        
        # Calculate metrics
        metrics = SecurityMetrics.analyze_images(img_data, base64.b64decode(encrypted['encrypted_image']))
        
        return JSONResponse(content={
            "success": True,
            "encryption_success": encrypted['success'],
            "decryption_success": decrypted['success'],
            "npcr": metrics.get('npcr', 0),
            "uaci": metrics.get('uaci', 0),
            "message": "Test completed successfully"
        })
        
    except Exception as e:
        return JSONResponse(content={
            "success": False,
            "error": str(e)
        }, status_code=500)
