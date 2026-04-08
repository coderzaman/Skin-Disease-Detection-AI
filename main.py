from fastapi import FastAPI, UploadFile, File
import uvicorn
import shutil
import os
from inference import load_skin_model, predict_skin_disease  # Custom CNN inference module
from llm_advisor import get_skin_advice  # Custom LLM reasoning module

app = FastAPI(title="Skin Disease Detection API with LLM Advisor")

# 1. Load the pre-trained CNN model globally on startup to optimize performance
MODEL = load_skin_model('best_skin_model.keras')

@app.post("/analyze_skin")
async def analyze_skin(file: UploadFile = File(...)):
    """
    Endpoint to receive a skin image, classify the disease using CNN,
    and generate medical reasoning/advice using Gemini LLM.
    """
    
    # 2. Save the uploaded image temporarily for processing
    temp_file = f"temp_{file.filename}"
    with open(temp_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    try:
        # 3. Perform image classification using the CNN model
        prediction = predict_skin_disease(MODEL, temp_file)
        disease_name = prediction["disease"]
        confidence_score = round(prediction["confidence"], 2)

        # 4. Fetch professional reasoning and advice from LLM (Gemini)
        # This returns recommendations, next steps, and home care tips based on the predicted disease
        advice = get_skin_advice(disease_name)
        
        # Clean up: Delete the temporary file after processing
        os.remove(temp_file)
        
        # 5. Return the final structured response as per assignment requirements
        return {
            "disease": disease_name,
            "confidence": confidence_score,
            "recommendations": advice.get("recommendations", "Information not available"),
            "next_steps": advice.get("next_steps", "Consult a certified dermatologist"),
            "tips": advice.get("tips", "Keep the affected area clean and dry")
        }

    except Exception as e:
        # Error handling: Ensure temp file is removed even if a crash occurs
        if os.path.exists(temp_file):
            os.remove(temp_file)
        return {"error": f"An error occurred during analysis: {str(e)}"}

if __name__ == "__main__":
    # Start the FastAPI server using Uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)