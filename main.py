from fastapi import FastAPI, UploadFile, File, HTTPException
from google import genai
from PIL import Image
import io
import os

# Load Gemini API Key from environment variable
API_KEY = os.environ.get("GEMINI_API_KEY", "API_KEY_HERE_IF_NOT_SET") 

app = FastAPI()

# Initialise Gemini Client
try:
    client = genai.Client(api_key=API_KEY)
except Exception as e:
    # กรณีที่ไม่สามารถเริ่มต้น Client ได้ อาจจะเนื่องจากคีย์ว่าง
    print(f"Error initializing Gemini client: {e}")
    client = None

@app.post("/analyze-shoe")
async def analyze_shoe(image: UploadFile = File(...)):
    
    # Check if the Gemini client was successfully created
    if not client:
        raise HTTPException(
            status_code=500, 
            detail="Gemini Client is not configured. Please check GEMINI_API_KEY."
        )
        
    # Read uploaded image bytes
    img_bytes = await image.read()
    
    # Convert bytes to PIL Image for Gemini Vision
    try:
        img_pil = Image.open(io.BytesIO(img_bytes))
    except Exception:
        raise HTTPException(
            status_code=400, 
            detail="Invalid image file uploaded."
        )

    # Prompt for LLM
    prompt = (
        "You are a public shoe-drying kiosk with a fan + heater. "
        "Assume the temperature is moderate (40–55°C) and drying time "
        "should not exceed 1 hour (60 minutes) to avoid damage. "
        "Suggest a recommended drying time based on shoe type and apparent thickness/material. "
        "Return the output STRICTLY in Thai. "
        "Output format:\n"
        "1) Shoe type with short description (e.g., รองเท้าผ้าใบ (ความหนาปานกลาง))\n"
        "2) Recommended drying time in minutes (e.g., เวลาที่แนะนำ: 40 นาที)\n"
    )

    try:
        # Call Gemini Vision to analyze the shoe image
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[
                img_pil,   # image input
                prompt     # instruction
            ]
        )

        result = response.text

        # Check if the result is a valid text response
        if not result:
             raise Exception("Gemini returned an empty response.")

        return {
            "status": "success",
            "result": result
        }
    
    except Exception as e:
        # Return specific error message from Gemini/API call
        print(f"Gemini API Error: {e}")
        raise HTTPException(
            status_code=500, 
            detail=f"Gemini API processing failed: {str(e)}"
        )
        
@app.get("/")
def read_root():
    return {"status": "ok", "message": "Shoe Analyzer API is running."}

@app.get("/analyze-shoe")
def analyze_shoe_test():
    return {"message": "Use POST method to send an image file."}