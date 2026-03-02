from pydantic import BaseModel, Field
from typing import List


# -------------------------
# Experience
# -------------------------
class Experience(BaseModel):
    title: str = ""
    company: str = ""
    location: str = ""
    duration: str = ""
    description: str = ""


# -------------------------
# Education
# -------------------------
class Education(BaseModel):
    degree: str = ""
    institution: str = ""
    location: str = ""
    year: str = ""


# -------------------------
# Certification
# -------------------------
class Certification(BaseModel):
    name: str = ""
    issuer: str = ""
    year: str = ""


# -------------------------
# Language
# -------------------------
class Language(BaseModel):
    language: str = ""
    proficiency: str = ""


# -------------------------
# Additional Sections
# -------------------------
class AdditionalSections(BaseModel):
    trainings: List[str] = Field(default_factory=list)
    internships: List[str] = Field(default_factory=list)
    projects: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    volunteering: List[str] = Field(default_factory=list)


# -------------------------
# ATS Score Breakdown
# -------------------------
class ATSScoreBreakdown(BaseModel):
    skills: int = 0
    experience: int = 0
    education: int = 0
    certifications: int = 0
    completeness: int = 0


# -------------------------
# Main Document Model
# -------------------------
class DocumentData(BaseModel):

    name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""

    skills: List[str] = Field(default_factory=list)

    experience: List[Experience] = Field(default_factory=list)

    education: List[Education] = Field(default_factory=list)

    certifications: List[Certification] = Field(default_factory=list)

    languages: List[Language] = Field(default_factory=list)

    additional_sections: AdditionalSections = Field(
        default_factory=AdditionalSections
    )

    ats_score: int = 0

    ats_score_breakdown: ATSScoreBreakdown = Field(
        default_factory=ATSScoreBreakdown
    )

    ats_strengths: List[str] = Field(default_factory=list)

    ats_gaps: List[str] = Field(default_factory=list)

    ats_recommendations: List[str] = Field(default_factory=list)