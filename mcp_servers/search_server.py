"""
Search MCP Server - Simulates MCP tool for medical literature search
MCP Server - Course Concept #2
"""

from typing import Dict, List

class SearchServer:
    """Simulates MCP tool for searching medical literature and guidelines"""
    
    # Simulated knowledge base of medical conditions
    KNOWLEDGE_BASE = {
        "lung opacity": {
            "conditions": [
                "Pneumonia",
                "Lung carcinoma",
                "Tuberculosis",
                "Pulmonary abscess"
            ],
            "guidelines": [
                "Fleischner Society Guidelines for incidental pulmonary nodules",
                "NCCN Lung Cancer Screening Guidelines"
            ]
        },
        "anemia": {
            "conditions": [
                "Iron deficiency anemia",
                "Anemia of chronic disease",
                "B12/Folate deficiency",
                "Hemolytic anemia"
            ],
            "guidelines": [
                "WHO Hemoglobin thresholds for anemia",
                "ASH Clinical Practice Guidelines on Iron Deficiency Anemia"
            ]
        },
        "elevated wbc": {
            "conditions": [
                "Bacterial infection",
                "Viral infection",
                "Leukemia",
                "Stress response"
            ],
            "guidelines": [
                "IDSA Guidelines for Community-Acquired Pneumonia",
                "Surviving Sepsis Campaign Guidelines"
            ]
        }
    }
    
    @staticmethod
    def search(query: str) -> Dict:
        """Search the simulated medical knowledge base"""
        results = {
            "query": query,
            "matches": [],
            "guidelines": []
        }
        
        query_lower = query.lower()
        for key, data in SearchServer.KNOWLEDGE_BASE.items():
            if key in query_lower or any(word in query_lower for word in key.split()):
                results["matches"].extend(data["conditions"])
                results["guidelines"].extend(data["guidelines"])
        
        if not results["matches"]:
            results["matches"].append("No specific matches found - consult specialist")
        
        return results
    
    @staticmethod
    def get_drug_interactions(medications: List[str]) -> List[str]:
        """Simulate drug interaction checking"""
        interactions = []
        med_lower = [m.lower() for m in medications]
        
        if "amoxicillin" in med_lower and "warfarin" in med_lower:
            interactions.append("Amoxicillin may increase warfarin effect - monitor INR")
        
        if "ferrous sulfate" in med_lower and "antacids" in med_lower:
            interactions.append("Antacids reduce iron absorption - space by 2 hours")
        
        return interactions if interactions else ["No significant interactions detected"]
