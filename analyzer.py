import os
import json
from typing import List, Optional
from pydantic import BaseModel, Field, ValidationError
from openai import AzureOpenAI
import google.generativeai as genai
from prompts import SCRIPT_ANALYSIS_PROMPT


# Pydantic Models for Strict Validation
class EmotionalAnalysis(BaseModel):
    dominant_emotions: List[str]
    emotional_arc: str


class EngagementFactors(BaseModel):
    opening_hook: str
    character_conflict: str
    tension: str
    cliffhanger: str


class Engagement(BaseModel):
    overall_score: float = Field(ge=0.0, le=10.0)
    factors: EngagementFactors


class Improvement(BaseModel):
    category: str
    suggestion: str


class SuspenseMoment(BaseModel):
    moment: str
    reason: str


class ScriptAnalysisResponse(BaseModel):
    summary: str
    emotional_analysis: EmotionalAnalysis
    engagement: Engagement
    improvements: List[Improvement]
    suspenseful_moment: Optional[SuspenseMoment] = None


class AIAnalyzer:
    def __init__(self, provider=None, **kwargs):
        # Auto-detect provider from ENV if not specified
        if not provider:
            if os.environ.get("AZURE_OPENAI_API_KEY"):
                self.provider = "azure"
            elif os.environ.get("GEMINI_API_KEY"):
                self.provider = "gemini"
            else:
                self.provider = None
        else:
            self.provider = provider

        self.config = kwargs

    def _validate_response(self, data: dict):
        """Validates the raw LLM output against the Pydantic schema."""
        if "error" in data:
            return data

        try:
            validated = ScriptAnalysisResponse(**data)
            return validated.model_dump()
        except ValidationError as e:
            return {"error": f"LLM Output Validation Error: {str(e)}"}

    def _analyze_azure(self, script_text):
        api_key = self.config.get("api_key") or os.environ.get("AZURE_OPENAI_API_KEY")
        endpoint = self.config.get("endpoint") or os.environ.get(
            "AZURE_OPENAI_ENDPOINT"
        )
        deployment = self.config.get("deployment") or os.environ.get(
            "AZURE_OPENAI_DEPLOYMENT", "gpt-4o"
        )
        api_version = self.config.get("api_version") or os.environ.get(
            "AZURE_OPENAI_API_VERSION", "2024-02-15-preview"
        )

        if not api_key or not endpoint or not deployment:
            return {
                "error": "Azure OpenAI configuration missing (Check API Key, Endpoint, and Deployment in environment)."
            }

        try:
            client = AzureOpenAI(
                api_key=api_key, api_version=api_version, azure_endpoint=endpoint
            )
            prompt = SCRIPT_ANALYSIS_PROMPT.format(script_text=script_text)

            response = client.chat.completions.create(
                model=deployment,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional script analyzer.",
                    },
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
            )
            data = json.loads(response.choices[0].message.content)
            return self._validate_response(data)
        except Exception as e:
            return {"error": f"Azure Error: {str(e)}"}

    def _analyze_gemini(self, script_text):
        api_key = self.config.get("api_key") or os.environ.get("GEMINI_API_KEY")
        model_name = self.config.get("deployment") or os.environ.get(
            "GEMINI_MODEL", "gemini-1.5-pro-latest"
        )

        if not api_key:
            return {"error": "Gemini API key missing in environment."}

        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(model_name)
            prompt = SCRIPT_ANALYSIS_PROMPT.format(script_text=script_text)

            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    response_mime_type="application/json"
                ),
            )
            data = json.loads(response.text)
            return self._validate_response(data)
        except Exception as e:
            return {"error": f"Gemini Error: {str(e)}"}

    def analyze_script(self, script_text: str):
        if self.provider == "azure":
            return self._analyze_azure(script_text)
        elif self.provider == "gemini":
            return self._analyze_gemini(script_text)
        else:
            return {
                "error": "No model provider configured. Set AZURE_OPENAI_API_KEY or GEMINI_API_KEY."
            }
