"""
FastAPI application for plan name prediction using sentence transformers.

This API accepts payer name and dirty plan name as input and returns:
- Clean plan name
- Plan type
- Line of business (LOB)
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib
import re
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Plan Name Prediction API",
    description="Predict clean plan names, plan types, and LOB from dirty plan names",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for models (loaded on startup)
sentence_model = None
le_plan_name = None
le_plan_type = None
le_lob = None
model_plan_name = None
model_plan_type = None
model_lob = None


def clean_text(text: str) -> str:
    """
    Standardize text data for matching.
    
    Args:
        text: Input text string
        
    Returns:
        Cleaned text string
    """
    if not text or text.strip() == "":
        return ""
    text = str(text).lower()
    text = re.sub(r'[\W_]', ' ', text)  # Remove punctuation
    text = re.sub(r'\s+', ' ', text).strip()  # Strip extra whitespace
    return text


@app.on_event("startup")
async def load_models():
    """Load all models on application startup."""
    global sentence_model, le_plan_name, le_plan_type, le_lob
    global model_plan_name, model_plan_type, model_lob
    
    try:
        logger.info("Loading models...")
        
        # Load sentence transformer model
        logger.info("Loading sentence transformer model...")
        sentence_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        
        # Load label encoders
        logger.info("Loading label encoders...")
        le_plan_name = joblib.load('le_plan_name_st.joblib')
        le_plan_type = joblib.load('le_plan_type_st.joblib')
        le_lob = joblib.load('le_lob_st.joblib')
        
        # Load prediction models
        logger.info("Loading prediction models...")
        model_plan_name = joblib.load('model_plan_name_st.joblib')
        model_plan_type = joblib.load('model_plan_type_st.joblib')
        model_lob = joblib.load('model_lob_st.joblib')
        
        logger.info("✓ All models loaded successfully!")
        
    except Exception as e:
        logger.error(f"Error loading models: {str(e)}")
        raise


# Pydantic models for request/response
class PredictionRequest(BaseModel):
    """Request model for plan prediction."""
    payer_name: str = Field(..., description="Name of the insurance payer", example="AARP Medicare Complete")
    dirty_plan_name: str = Field(..., description="Dirty/raw plan name to be cleaned", example="LPPO-AARP MEDICARE ADVANTAGE PATRIOT NO RX TX-0005")
    
    class Config:
        schema_extra = {
            "example": {
                "payer_name": "AARP Medicare Complete",
                "dirty_plan_name": "LPPO-AARP MEDICARE ADVANTAGE PATRIOT NO RX TX-0005"
            }
        }


class PredictionResponse(BaseModel):
    """Response model for plan prediction."""
    payer_name: str = Field(..., description="Original payer name from request")
    dirty_plan_name: str = Field(..., description="Original dirty plan name from request")
    clean_plan_name: str = Field(..., description="Predicted clean plan name")
    plan_type: str = Field(..., description="Predicted plan type (e.g., PPO, HMO)")
    line_of_business: str = Field(..., description="Predicted line of business (e.g., Medicare, Commercial)")
    
    class Config:
        schema_extra = {
            "example": {
                "payer_name": "AARP Medicare Complete",
                "dirty_plan_name": "LPPO-AARP MEDICARE ADVANTAGE PATRIOT NO RX TX-0005",
                "clean_plan_name": "LPPO-AARP MEDICARE ADVANTAGE FROM UHC TX-0005 (PPO",
                "plan_type": "PPO",
                "line_of_business": "Medicare"
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    message: str


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return {
        "status": "healthy",
        "message": "Plan Name Prediction API is running. Visit /docs for API documentation."
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    if sentence_model is None:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    return {
        "status": "healthy",
        "message": "All models loaded and ready"
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict_plan(request: PredictionRequest):
    """
    Predict clean plan name, plan type, and LOB from dirty plan name.
    
    Args:
        request: PredictionRequest containing payer_name and dirty_plan_name
        
    Returns:
        PredictionResponse with predictions
        
    Raises:
        HTTPException: If models are not loaded or prediction fails
    """
    try:
        # Validate models are loaded
        if sentence_model is None:
            raise HTTPException(status_code=503, detail="Models not loaded")
        
        # Validate input
        if not request.payer_name.strip() or not request.dirty_plan_name.strip():
            raise HTTPException(status_code=400, detail="payer_name and dirty_plan_name cannot be empty")
        
        # Clean the input texts
        payer_cleaned = clean_text(request.payer_name)
        plan_cleaned = clean_text(request.dirty_plan_name)
        
        # Create combined name (same as training data)
        combined_name = f"{payer_cleaned} {plan_cleaned}"
        
        # Generate embedding
        embedding = sentence_model.encode([combined_name], convert_to_numpy=True)
        
        # Make predictions
        pred_plan_name_encoded = model_plan_name.predict(embedding)
        pred_plan_type_encoded = model_plan_type.predict(embedding)
        pred_lob_encoded = model_lob.predict(embedding)
        
        # Decode predictions
        pred_plan_name = le_plan_name.inverse_transform(pred_plan_name_encoded)[0]
        pred_plan_type = le_plan_type.inverse_transform(pred_plan_type_encoded)[0]
        pred_lob = le_lob.inverse_transform(pred_lob_encoded)[0]
        
        # Return response
        return PredictionResponse(
            payer_name=request.payer_name,
            dirty_plan_name=request.dirty_plan_name,
            clean_plan_name=pred_plan_name,
            plan_type=pred_plan_type,
            line_of_business=pred_lob
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
