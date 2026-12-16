from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import List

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

class VoteCreate(BaseModel):
    voter_id: int
    candidate_id: int

class VoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    voter_id: int
    candidate_id: int

class CandidateStats(BaseModel):
    candidate_id: int
    name: str
    party: str | None
    votes: int
    percentage: float

class StatisticsOut(BaseModel):
    total_votes: int
    total_voters_who_voted: int
    candidates: List[CandidateStats]
