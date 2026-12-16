from pydantic import BaseModel, EmailStr, Field, ConfigDict

class VoterCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: EmailStr

class VoterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    has_voted: bool

class CandidateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    party: str | None = Field(default=None, min_length=1, max_length=20)

class CandidateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    party: str | None = None
    votes: int