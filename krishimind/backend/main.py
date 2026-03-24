from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Any
import os
import json
from groq import Groq

app = FastAPI(title="KrishiMind API")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Groq client
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "YOUR_GROQ_API_KEY_HERE")
groq_client = Groq(api_key=GROQ_API_KEY)
MODEL = "llama-3.3-70b-versatile"

def call_groq(prompt: str) -> dict:
    try:
        response = groq_client.chat.completions.create(
            messages=[
                {"role": "user", "content": prompt}
            ],
            model=MODEL,
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        content = response.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Error: {str(e)}")

# Models
class CropRequest(BaseModel):
    soil_color: str
    texture: str
    moisture: str
    last_crop: str
    state: str
    pincode: str
    language: str
    season: str = "Pre-monsoon"

class SeedRequest(BaseModel):
    crop_name: str
    state: str
    soil_type: str
    acreage: float

class DiseaseRequest(BaseModel):
    crop_id: str
    part_scanned: str
    symptoms: str
    language: str
    linked_to_plan: bool = False

class PlanRequest(BaseModel):
    crop_name: str
    seed_variety: str
    acreage: float
    state: str
    sow_date: str
    growth_cycle_days: int

@app.get("/api/health")
def health_check():
    return {"status": "ok", "ai": "groq", "model": MODEL}

@app.post("/api/recommend/crop")
def recommend_crop(req: CropRequest):
    prompt = f"""
You are expert Indian agronomist.
Farmer from {req.state} has {req.soil_color} soil, {req.texture} texture, {req.moisture} moisture, last grew {req.last_crop}.
Current season: {req.season}.
Recommend TOP 3 crops for maximum yield.
Return ONLY valid JSON:
{{
  "recommendations": [{{
    "rank": 1, "crop_name": "string", "crop_name_hindi": "string",
    "crop_emoji": "string", "suitability_score": 9,
    "expected_yield_qtl_per_acre": "string",
    "growth_cycle_days": 120, "best_sow_month": "string",
    "water_requirement": "string", "market_demand": "string",
    "avg_price_per_qtl": 2000, "seed_variety": "string",
    "reasoning": "string", "confidence": "string"
  }}],
  "soil_summary": "string", "general_advice": "string"
}}
"""
    return call_groq(prompt)

@app.post("/api/recommend/seeds")
def recommend_seeds(req: SeedRequest):
    prompt = f"""
Recommend TOP 3 seed varieties for {req.crop_name} in {req.state} with {req.soil_type}.
Farm area: {req.acreage} acres.
Return ONLY valid JSON:
{{
  "seeds": [{{
    "rank": 1, "variety_name": "string", "variety_name_hindi": "string",
    "expected_yield_qtl_per_acre": "string",
    "disease_resistance": 4,
    "price_per_kg": 200, "total_cost_for_farm": 1000,
    "availability": "string", "why_recommended": "string"
  }}],
  "sowing_instructions": "string"
}}
"""
    return call_groq(prompt)

@app.post("/api/disease/diagnose")
def diagnose_disease(req: DiseaseRequest):
    prompt = f"""
You are expert plant pathologist.
Crop: {req.crop_id}, Part: {req.part_scanned}
Farmer describes EXACTLY: '{req.symptoms}'
Diagnose based ONLY on these symptoms.
Language for response details: {req.language}.
Return ONLY valid JSON:
{{
  "diagnosis": {{
    "disease_name": "string", "disease_name_hindi": "string",
    "pathogen_type": "string", "confidence": "95%",
    "severity": "early/moderate/severe",
    "description": "string", "spread_risk": "string",
    "immediate_action": "string"
  }},
  "treatment_plan": {{
    "summary": "string",
    "days": [{{"day": 1, "title": "string", "actions": ["string"]}}],
    "pesticides": [{{
      "name": "string", "type": "string", "active_ingredient": "string",
      "dose_per_litre": "string", "price_per_litre": 500,
      "availability": "string", "effectiveness": 4
    }}],
    "fertilisers": [{{
      "name": "string", "npk_ratio": "string", "dose_per_acre": "string",
      "price_per_kg": 50, "why_needed": "string"
    }}],
    "organic_options": [{{
      "name": "string", "dose": "string", "price_per_litre": 150, "benefit": "string"
    }}],
    "do_not_do": ["string"], "prevention_tips": ["string"]
  }},
  "when_to_see_expert": "string"
}}
"""
    return call_groq(prompt)

@app.post("/api/plan/generate")
def generate_plan(req: PlanRequest):
    prompt = f"""
Create detailed farming plan for {req.crop_name} using {req.seed_variety} on {req.acreage} acres in {req.state}. 
Sowing: {req.sow_date}. Growth cycle: {req.growth_cycle_days} days.
Consider weather patterns for {req.state}.
Return ONLY valid JSON with phases:
{{
  "plan_title": "string", "crop_name": "string", "acreage": {req.acreage},
  "sow_date": "string", "harvest_date": "string",
  "phases": [{{
    "phase_number": 1, "phase_name": "string",
    "day_start": 0, "day_end": 30,
    "tasks": [{{
      "day": 5, "title": "string", "description": "string",
      "category": "water/fertilizer/pest/harvest",
      "inputs": [{{"item": "string", "quantity_per_acre": "string", "cost": 500}}],
      "weather_note": "string", "priority": "high/medium/low"
    }}]
  }}],
  "total_cost": 10000, "cost_breakdown": {{"seeds": 2000, "fertilizer": 3000}},
  "expected_yield_qtl": 50
}}
"""
    return call_groq(prompt)

@app.get("/api/weather/{pincode}")
def get_weather(pincode: str):
    prompt = f"""
Provide a realistic seasonal weather estimate for an Indian farming region with pincode {pincode}.
Return ONLY valid JSON:
{{
  "temperature_c": 32,
  "humidity": 65,
  "condition": "Sunny with scattered clouds",
  "wind_speed": 12,
  "farming_advice": ["string", "string"]
}}
"""
    return call_groq(prompt)

@app.get("/api/market/prices")
def get_market_prices(crop: str):
    prompt = f"""
Provide realistic current mandi prices in India for {crop} across 5 different major city mandis.
Return ONLY valid JSON:
{{
  "prices": [{{"mandi": "string", "state": "string", "modal_price": 2500, "trend": "↑"}}],
  "best_mandi": "string", "best_price": 2600
}}
"""
    return call_groq(prompt)

@app.get("/api/schemes")
def get_schemes():
    prompt = f"""
Provide a list of 10 currently active real Indian government agricultural schemes.
Categorize them as Income, Insurance, Subsidy, Solar, or Loans.
Return ONLY valid JSON:
{{
  "schemes": [{{
    "name": "PM-Kisan Samman Nidhi", 
    "benefit": "₹6000 per year", 
    "eligibility": "Small and marginal farmers",
    "url": "https://pmkisan.gov.in/", 
    "category": "Income"
  }}]
}}
"""
    return call_groq(prompt)
