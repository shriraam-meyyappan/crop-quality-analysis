import os
import json
from typing import Dict, Any
from schemas import AIAnalysisResult

try:
    import google.generativeai as genai
    from PIL import Image
    import io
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
   * Examples: "some broken grains", "visible impurities", "good color and uniform size", "slight discoloration"

4. **defects**
   * List any visible defects (e.g., "weevil damage", "fungus", "sprouted grains")
   * Empty array if none visible.

5. **confidence**
   * Value between 0 and 1 indicating confidence in prediction

---
**OUTPUT FORMAT (STRICT JSON ONLY)**
{
"grade": "",
"variety": "",
"quality_notes": [],
"defects": [],
"confidence": 0.0
}
"""

def initialize_genai():
    if not HAS_GENAI:
        raise ImportError("google-generativeai and pillow are required for image analysis")
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("WARNING: GEMINI_API_KEY environment variable is not set.")
        # We will not raise an error here so the app can start without it, but it will fail on inference.
    else:
        genai.configure(api_key=api_key)

def analyze_crop_image(image_bytes: bytes) -> AIAnalysisResult:
    initialize_genai()
    
    try:
        img = Image.open(io.BytesIO(image_bytes))
        model = genai.GenerativeModel('gemini-1.5-flash',
                                      system_instruction=SYSTEM_PROMPT,
                                      generation_config={"response_mime_type": "application/json"})
        
        response = model.generate_content([img, "Analyze this crop bag image and extract the quality attributes."])
        
        try:
            data = json.loads(response.text)
        except json.JSONDecodeError:
            text = response.text.strip()
            if text.startswith('```json'): text = text[7:]
            if text.endswith('```'): text = text[:-3]
            data = json.loads(text.strip())
            
        return AIAnalysisResult(**data)
            
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        # Return fallback data if Gemini fails or is not configured
        return AIAnalysisResult(
            grade="Uncertain",
            variety="Unknown",
            quality_notes=["AI analysis failed or not configured."],
            defects=[],
            confidence=0.0
        )
