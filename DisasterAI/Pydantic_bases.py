from pydantic import BaseModel, Field


class ResourceAssessmentInput(BaseModel):
    scenario: str = Field(description="Emergency scenario description")
    disaster_type: str = Field(description="Type of disaster")
    resource_level: str = Field(description="Current resource availability level")


class VictimScoringInput(BaseModel):
    scenario: str = Field(description="Victim description and symptoms")
    disaster_type: str = Field(description="Type of disaster context")