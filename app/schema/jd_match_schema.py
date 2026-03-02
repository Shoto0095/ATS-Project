from pydantic import BaseModel, Field
from typing import List


class JDMatchResult(BaseModel):

    match_percentage: int = Field(
        description="Percentage of job description matched with resume (0-100)"
    )

    matched_requirements: List[str] = Field(
        default_factory=list,
        description="Requirements present in resume"
    )

    missing_requirements: List[str] = Field(
        default_factory=list,
        description="Requirements missing from resume"
    )

    match_summary: str = Field(
        default="",
        description="Brief explanation of match"
    )