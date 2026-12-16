from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from database import Base

class voters(Base):
    __tablename__ = "voters"
    id= Column(Integer,autoincrement=True, primary_key=True)
    name = Column(String(50), nullable=False)
    email = Column(String(50), nullable=False, unique=True)
    has_voted = Column(Boolean, nullable=False, default=False)


class candidates(Base):
    __tablename__ = "candidates"
    id= Column(Integer,autoincrement=True, primary_key=True)
    name = Column(String(50), nullable=False)
    party = Column(String(20))
    votes = Column(Integer, nullable=False, default=0)

class votes(Base):
    __tablename__ = "votes"
    id= Column(Integer,autoincrement=True, primary_key=True)
    voter_id = Column(Integer, ForeignKey("voters.id"), nullable=False, unique=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)