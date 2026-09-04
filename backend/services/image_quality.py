import cv2
import numpy as np

def analyze_image_quality(image_bytes: bytes) -> dict:
    """
    Analyzes image quality using OpenCV:
    - Blur detection (Laplacian variance)
    - Brightness (average pixel intensity)
    - Contrast (std dev of pixel intensity)
    - Resolution check
    """
    try:
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None:
            return {
                "success": False,
                "error": "Failed to decode image bytes",
                "blur_score": 0,
                "is_blurry": True,
                "brightness": 0,
                "is_poor_lighting": True,
                "contrast": 0,
                "resolution": "Unknown",
                "status": "FAIL"
            }

        height, width = img.shape[:2]
        resolution = f"{width}x{height}"

        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 1. Blur Detection (Variance of Laplacian)
        # Higher score = sharper image. Usually, scores below 80-100 are blurry.
        laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        is_blurry = bool(laplacian_var < 70.0)

        # 2. Brightness (Mean pixel intensity)
        # Scale: 0 (black) to 255 (white). Below 50 is too dark, above 220 is washed out.
        brightness = float(np.mean(gray))
        is_poor_lighting = bool(brightness < 45.0 or brightness > 230.0)

        # 3. Contrast (Standard deviation of pixel intensity)
        # Below 20 indicates very flat lighting / low contrast.
        contrast = float(np.std(gray))
        is_low_contrast = bool(contrast < 15.0)

        # Overall recommendation
        status = "PASS"
        issues = []
        if is_blurry:
            status = "WARNING"
            issues.append("Image is blurry. Retake with steady camera.")
        if is_poor_lighting:
            status = "WARNING"
            issues.append("Poor lighting detected (too dark or overexposed).")
        if is_low_contrast:
            status = "WARNING"
            issues.append("Low image contrast. Adjust lighting angle.")

        # Cap scores to a nice clean format
        return {
            "success": True,
            "blur_score": round(laplacian_var, 2),
            "is_blurry": is_blurry,
            "brightness": round(brightness, 2),
            "is_poor_lighting": is_poor_lighting,
            "contrast": round(contrast, 2),
            "is_low_contrast": is_low_contrast,
            "resolution": resolution,
            "status": status,
            "issues": issues
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "blur_score": 0,
            "is_blurry": True,
            "brightness": 0,
            "is_poor_lighting": True,
            "contrast": 0,
            "resolution": "Error",
            "status": "FAIL",
            "issues": [f"Processing error: {str(e)}"]
        }
