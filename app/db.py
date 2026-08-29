import os
from dotenv import load_dotenv
from neo4j import GraphDatabase, Driver
from fastapi import HTTPException

load_dotenv()

COGNODB_URI = os.getenv("COGNODB_URI", "")
COGNODB_USER = os.getenv("COGNODB_USER", "cognodb")
COGNODB_PASSWORD = os.getenv("COGNODB_PASSWORD", "")

_driver: Driver | None = None

def get_driver() -> Driver:
    global _driver
    if _driver is None:
        if not COGNODB_URI or not COGNODB_PASSWORD:
            raise RuntimeError("Database credentials are not configured in environment variables.")
        _driver = GraphDatabase.driver(COGNODB_URI, auth=(COGNODB_USER, COGNODB_PASSWORD))
    return _driver

def verify_connection():
    try:
        driver = get_driver()
        driver.verify_connectivity()
        return True
    except Exception as exc:
        print(f"Warning: Database connectivity check failed: {exc}")
        return False

def close_driver():
    global _driver
    if _driver:
        _driver.close()
        _driver = None

def run_query(query: str, parameters: dict | None = None):
    try:
        driver = get_driver()
        with driver.session() as session:
            result = session.run(query, parameters or {})
            return [record.data() for record in result]
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Graph database query failed: {str(exc)}")