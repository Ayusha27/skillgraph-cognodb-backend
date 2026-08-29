from pydantic import BaseModel

class SkillGapResponse(BaseModel):
    role: str
    missingSkills: list[str]
    missingCount: int

class CareerTransitionPath(BaseModel):
    currentRole: str
    targetRole: str
    transferableSkills: list[str]
    skillsToAcquire: list[str]
    transitionComplexity: int

class GraphVisualNode(BaseModel):
    id: str
    label: str
    type: str

class GraphVisualEdge(BaseModel):
    source: str
    target: str
    type: str

class GraphData(BaseModel):
    nodes: list[GraphVisualNode]
    edges: list[GraphVisualEdge]