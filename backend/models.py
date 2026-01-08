from pydantic import BaseModel, Field
from typing import List, Optional

class AnalysisBlock(BaseModel):
    summary: str = Field(description="A single punchy sentence answering 'What is this for Corning?'")
    short_version: str = Field(description="3-5 bullet points summarizing key aspects")
    extended_version: str = Field(description="A deep-dive paragraph (approx 150 words) with detailed reasoning")
    score: int = Field(description="Integer 0-10 rating")

class ChallengeCard(BaseModel):
    id: str
    theme: str          # Parent Theme
    sub_theme: str      # Parent Sub-theme
    title: str
    description: str    # Initial problem description
    tech_analysis: Optional[AnalysisBlock] = None # Result of CTO Prompt
    biz_analysis: Optional[AnalysisBlock] = None  # Result of PM Prompt
