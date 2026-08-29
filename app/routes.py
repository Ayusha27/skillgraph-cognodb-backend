from fastapi import APIRouter, Query
from app.db import run_query

router = APIRouter(prefix="/api")

@router.get("/health")
def health_check():
    data = run_query("RETURN 1 AS status")
    return {"status": "ok", "db_connected": len(data) > 0}

@router.get("/graph-data")
def get_full_graph():
    """Returns the visual graph for frontend force-directed layout."""
    query = """
    MATCH (n)
    OPTIONAL MATCH (n)-[r]->(m)
    RETURN collect(DISTINCT {id: id(n), label: coalesce(n.name, n.title), type: labels(n)[0]}) AS nodes,
           collect(DISTINCT {source: id(n), target: id(m), type: type(r)}) AS edges
    """
    results = run_query(query)
    return results[0] if results else {"nodes": [], "edges": []}

@router.get("/employee/{employee_id}/skill-gaps")
def analyze_skill_gaps(employee_id: str, target_role_id: str):
    """
    2-hop traversal:
    Finds skills required by a target role that the employee does NOT have.
    """
    query = """
    MATCH (e:Employee {id: $empId})
    MATCH (target:Role {id: $roleId})-[:REQUIRES_SKILL]->(reqSkill:Skill)
    WHERE NOT (e)-[:POSSESSES]->(reqSkill)
    OPTIONAL MATCH (reqSkill)-[:PART_OF_DOMAIN]->(d:Domain)
    RETURN reqSkill.id AS skillId,
           reqSkill.name AS skillName,
           reqSkill.importance AS importance,
           d.name AS domain
    ORDER BY reqSkill.importance DESC
    """
    return run_query(query, {"empId": employee_id, "roleId": target_role_id})

@router.get("/career-paths/{employee_id}")
def recommend_career_paths(employee_id: str):
    """
    Multi-hop pattern traversal:
    Matches target roles that require skills the employee possesses,
    calculating the match percentage across all required skills.
    """
    query = """
    MATCH (e:Employee {id: $empId})
    OPTIONAL MATCH (e)-[:CURRENTLY_IN]->(cur:Role)
    WITH e, collect(id(cur)) AS currentRoleIds
    MATCH (e)-[:POSSESSES]->(s:Skill)<-[:REQUIRES_SKILL]-(targetRole:Role)
    WHERE NOT id(targetRole) IN currentRoleIds
    WITH targetRole, count(DISTINCT s) AS matchingSkillsCount, collect(DISTINCT s.name) AS commonSkills
    MATCH (targetRole)-[:REQUIRES_SKILL]->(allReq:Skill)
    WITH targetRole, matchingSkillsCount, commonSkills, count(DISTINCT allReq) AS totalRequiredSkills
    RETURN targetRole.id AS roleId,
           targetRole.title AS roleTitle,
           matchingSkillsCount,
           totalRequiredSkills,
           commonSkills,
           round((1.0 * matchingSkillsCount / totalRequiredSkills) * 100.0) AS matchPercentage
    ORDER BY matchPercentage DESC
    """
    return run_query(query, {"empId": employee_id})

@router.get("/team-skill-redundancy")
def analyze_redundancy():
    """Identifies skills known by only 1 employee (Single Point of Failure)."""
    query = """
    MATCH (s:Skill)
    MATCH (e:Employee)-[:POSSESSES]->(s)
    WITH s, count(DISTINCT e) AS possessorCount, collect(DISTINCT e.name) AS employeeNames
    WHERE possessorCount = 1
    OPTIONAL MATCH (r:Role)-[:REQUIRES_SKILL]->(s)
    RETURN s.name AS criticalSkill,
           possessorCount,
           employeeNames[0] AS soleExpert,
           collect(DISTINCT r.title) AS requiredInRoles
    """
    return run_query(query)

@router.get("/team-skill-redundancy")
def analyze_redundancy(skill_id: str = Query(None)):
    """Identifies single-point-of-failure skills (skills known by only 1 person)."""
    query = """
    MATCH (s:Skill)
    OPTIONAL MATCH (e:Employee)-[:POSSESSES]->(s)
    WITH s, count(e) AS possessorCount, collect(e.name) AS employeeNames
    WHERE possessorCount = 1
    MATCH (r:Role)-[:REQUIRES_SKILL]->(s)
    RETURN s.name AS criticalSkill,
           possessorCount,
           employeeNames[0] AS soleExpert,
           collect(DISTINCT r.title) AS requiredInRoles
    """
    return run_query(query)