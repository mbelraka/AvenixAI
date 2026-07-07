"""
Guidelines MCP Server - Simulates MCP tool for clinical guidelines lookup
MCP Server - Course Concept #2
"""

from typing import Dict, List

class GuidelinesServer:
    """Simulates MCP tool for accessing clinical practice guidelines"""
    
    # Simulated clinical guidelines database
    GUIDELINES = {
        "pneumonia": {
            "source": "IDSA/ATS 2019",
            "recommendations": [
                "Amoxicillin 1g TID for 5 days (outpatient, no comorbidities)",
                "Amoxicillin-clavulanate 875/125mg BID (with comorbidities)",
                "Chest X-ray for diagnosis confirmation",
                "Sputum culture if hospitalized"
            ],
            "severity_scores": ["CURB-65", "PSI/PORT Score"]
        },
        "anemia": {
            "source": "ASH 2020",
            "recommendations": [
                "Complete iron studies (ferritin, TIBC, serum iron)",
                "Peripheral blood smear review",
                "Reticulocyte count",
                "Consider B12 and folate levels",
                "Ferrous sulfate 325mg daily if iron deficiency confirmed"
            ],
            "severity_scores": ["Hemoglobin level", "MCV classification"]
        },
        "lung_nodule": {
            "source": "Fleischner Society 2017",
            "recommendations": [
                "< 6mm: No routine follow-up (low risk)",
                "6-8mm: CT at 6-12 months, then consider CT at 18-24 months",
                "> 8mm: CT at 3 months, PET/CT, or tissue sampling",
                "Consider patient risk factors (smoking, family history)"
            ],
            "severity_scores": ["Brock Model", "Lung-RADS"]
        },
        "smoking_cessation": {
            "source": "USPSTF 2021",
            "recommendations": [
                "Ask about tobacco use at every visit",
                "Advise all tobacco users to quit",
                "Assess willingness to quit",
                "Assist with quit plan and pharmacotherapy",
                "Arrange follow-up within first week of quit date",
                "Consider: Varenicline, NRT, or Bupropion"
            ],
            "severity_scores": ["Pack-years", "Fagerström Test"]
        }
    }
    
    @staticmethod
    def lookup(condition: str) -> Dict:
        """Look up clinical guidelines for a condition"""
        condition_lower = condition.lower().replace(" ", "_")
        
        # Try exact match first
        if condition_lower in GuidelinesServer.GUIDELINES:
            return GuidelinesServer.GUIDELINES[condition_lower]
        
        # Try partial match
        for key, guideline in GuidelinesServer.GUIDELINES.items():
            if condition_lower in key or key in condition_lower:
                return guideline
        
        return {
            "source": "Not found",
            "recommendations": ["No specific guidelines found - consult specialist"],
            "severity_scores": []
        }
    
    @staticmethod
    def get_all_conditions() -> List[str]:
        """List all conditions with available guidelines"""
        return list(GuidelinesServer.GUIDELINES.keys())
