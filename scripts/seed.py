import os
import sys
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("COGNODB_URI")
USER = os.getenv("COGNODB_USER", "cognodb")
PWD = os.getenv("COGNODB_PASSWORD")

if not URI or not PWD:
    print("Error: COGNODB_URI and COGNODB_PASSWORD must be defined in .env")
    sys.exit(1)

def seed_database():
    driver = GraphDatabase.driver(URI, auth=(USER, PWD))
    with driver.session() as session:
        print("Clearing database...")
        session.run("MATCH (n) DETACH DELETE n;")

        print("Creating Domains and Skills...")
        session.run("""
        CREATE (d1:Domain {id: 'DOM-01', name: 'Cloud Infrastructure'}),
               (d2:Domain {id: 'DOM-02', name: 'Machine Learning'}),
               (d3:Domain {id: 'DOM-03', name: 'Backend Engineering'}),
               (d4:Domain {id: 'DOM-04', name: 'System Architecture'})

        CREATE (s1:Skill {id: 'SK-01', name: 'Kubernetes', importance: 'High'}),
               (s2:Skill {id: 'SK-02', name: 'FastAPI', importance: 'Medium'}),
               (s3:Skill {id: 'SK-03', name: 'Graph Databases', importance: 'High'}),
               (s4:Skill {id: 'SK-04', name: 'PyTorch', importance: 'High'}),
               (s5:Skill {id: 'SK-05', name: 'System Design', importance: 'Critical'}),
               (s6:Skill {id: 'SK-06', name: 'Docker', importance: 'High'}),
               (s7:Skill {id: 'SK-07', name: 'LLM Fine-tuning', importance: 'High'})

        CREATE (s1)-[:PART_OF_DOMAIN]->(d1),
               (s2)-[:PART_OF_DOMAIN]->(d3),
               (s3)-[:PART_OF_DOMAIN]->(d3),
               (s4)-[:PART_OF_DOMAIN]->(d2),
               (s5)-[:PART_OF_DOMAIN]->(d4),
               (s6)-[:PART_OF_DOMAIN]->(d1),
               (s7)-[:PART_OF_DOMAIN]->(d2)
        """)

        print("Creating Roles...")
        session.run("""
        CREATE (r1:Role {id: 'ROL-01', title: 'Senior Backend Engineer'}),
               (r2:Role {id: 'ROL-02', title: 'MLOps Architect'}),
               (r3:Role {id: 'ROL-03', title: 'Principal Systems Architect'})
        """)

        print("Linking Roles to Skills...")
        session.run("""
        MATCH (r1:Role {id: 'ROL-01'}), (s2:Skill {id: 'SK-02'}), (s3:Skill {id: 'SK-03'}), (s5:Skill {id: 'SK-05'}), (s6:Skill {id: 'SK-06'})
        CREATE (r1)-[:REQUIRES_SKILL]->(s2),
               (r1)-[:REQUIRES_SKILL]->(s3),
               (r1)-[:REQUIRES_SKILL]->(s5),
               (r1)-[:REQUIRES_SKILL]->(s6)
        """)

        session.run("""
        MATCH (r2:Role {id: 'ROL-02'}), (s1:Skill {id: 'SK-01'}), (s4:Skill {id: 'SK-04'}), (s6:Skill {id: 'SK-06'}), (s7:Skill {id: 'SK-07'})
        CREATE (r2)-[:REQUIRES_SKILL]->(s1),
               (r2)-[:REQUIRES_SKILL]->(s4),
               (r2)-[:REQUIRES_SKILL]->(s6),
               (r2)-[:REQUIRES_SKILL]->(s7)
        """)

        session.run("""
        MATCH (r3:Role {id: 'ROL-03'}), (s1:Skill {id: 'SK-01'}), (s3:Skill {id: 'SK-03'}), (s5:Skill {id: 'SK-05'})
        CREATE (r3)-[:REQUIRES_SKILL]->(s1),
               (r3)-[:REQUIRES_SKILL]->(s3),
               (r3)-[:REQUIRES_SKILL]->(s5)
        """)

        print("Creating Employees and Assignments...")
        session.run("""
        CREATE (e1:Employee {id: 'EMP-01', name: 'Alex Rivera', experienceYears: 4}),
               (e2:Employee {id: 'EMP-02', name: 'Sam Chen', experienceYears: 6}),
               (e3:Employee {id: 'EMP-03', name: 'Jordan Taylor', experienceYears: 2})
        """)

        session.run("""
        MATCH (e1:Employee {id: 'EMP-01'}), (r1:Role {id: 'ROL-01'}), (s2:Skill {id: 'SK-02'}), (s3:Skill {id: 'SK-03'}), (s6:Skill {id: 'SK-06'})
        CREATE (e1)-[:CURRENTLY_IN]->(r1),
               (e1)-[:POSSESSES]->(s2),
               (e1)-[:POSSESSES]->(s3),
               (e1)-[:POSSESSES]->(s6)
        """)

        session.run("""
        MATCH (e2:Employee {id: 'EMP-02'}), (r2:Role {id: 'ROL-02'}), (s1:Skill {id: 'SK-01'}), (s4:Skill {id: 'SK-04'}), (s6:Skill {id: 'SK-06'}), (s7:Skill {id: 'SK-07'})
        CREATE (e2)-[:CURRENTLY_IN]->(r2),
               (e2)-[:POSSESSES]->(s1),
               (e2)-[:POSSESSES]->(s4),
               (e2)-[:POSSESSES]->(s6),
               (e2)-[:POSSESSES]->(s7)
        """)

        session.run("""
        MATCH (e3:Employee {id: 'EMP-03'}), (r1:Role {id: 'ROL-01'}), (s2:Skill {id: 'SK-02'})
        CREATE (e3)-[:CURRENTLY_IN]->(r1),
               (e3)-[:POSSESSES]->(s2)
        """)

        print("Seeding complete.")

    driver.close()

if __name__ == "__main__":
    seed_database()