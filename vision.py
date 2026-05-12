"""Crop bag image analysis using Google Generative AI."""
import os
import json
from typing import Dict, Any

try:
    import google.generativeai as genai
    from PIL import Image
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

SYSTEM_PROMPT = """You are an AI assistant for an agri-tech platform. Your task is to analyze images of crop bags and suggest quality classification attributes.

You must:
* Focus only on visible quality indicators in the image
* Avoid hallucinating unknown details
* Provide structured output in strict JSON format
* Keep descriptions short, practical, and relevant for mandi usage

---
**USER INPUT**
You will receive:
* An image of a crop bag (sampled at warehouse/mandi)

---
**TASK**
Analyze the image and extract the following attributes:

1. **grade**
   * Possible values: "A", "B", "C", "Uncertain"
   * Based on visible cleanliness, uniformity, and damage

2. **variety**
   * Identify crop type if possible (e.g., Wheat, Rice, Maize, etc.)
   * If unclear, return "Unknown"

3. **quality_notes**
   * Short bullet-style notes (max 2-3 points)
   * Examples:
     * "some broken grains"
     * "visible impurities"
     * "good color and uniform size"
     * "slight discoloration"

4. **confidence**
   * Value between 0 and 1 indicating confidence in prediction

---
**OUTPUT FORMAT (STRICT JSON ONLY)**
{
"grade": "",
"variety": "",
"quality_notes": [],
"confidence": 0.0
}

---
**RULES**
* Do NOT include explanations outside JSON
* Do NOT assume details not visible in the image
* If image quality is poor, reduce confidence
* If unsure about grade or variety, use "Uncertain" or "Unknown"
* Keep output concise and usable for UI autofill

---
**GOAL**
Assist human operators by suggesting tags that they can review and edit before saving. Accuracy is helpful, but reliability and consistency are more important than guessing."""

def initialize_genai():
    """Initialize the Gemini API client."""
    if not HAS_GENAI:
        raise ImportError("google-generativeai and pillow are required for image analysis")
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is not set")
        
    genai.configure(api_key=api_key)

def analyze_crop_image(image_path_or_file) -> Dict[str, Any]:
    """
    Analyzes an image file using Gemini Vision to extract quality attributes.
    
    Args:
        image_path_or_file: A file path, file-like object, or PIL Image.
        
    Returns:
        A dictionary containing the parsed JSON attributes.
    """
    initialize_genai()
    
    try:
        if isinstance(image_path_or_file, str):
            img = Image.open(image_path_or_file)
        elif not isinstance(image_path_or_file, Image.Image):
            img = Image.open(image_path_or_file)
        else:
            img = image_path_or_file
            
        model = genai.GenerativeModel('gemini-1.5-flash',
                                      system_instruction=SYSTEM_PROMPT,
                                      generation_config={"response_mime_type": "application/json"})
        
        response = model.generate_content([img, "Analyze this crop bag image and extract the quality attributes."])
        
        # Parse the JSON response
        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            # Fallback if not strict JSON
            text = response.text.strip()
            if text.startswith('```json'):
                text = text[7:]
            if text.endswith('```'):
                text = text[:-3]
            return json.loads(text.strip())
            
    except Exception as e:
        raise Exception(f"Failed to analyze image: {str(e)}")
