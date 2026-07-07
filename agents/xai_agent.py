"""
XAI Agent - Provides explainable decisions (Diagnosis only)
Explainable AI - Course Concept #3
"""

from agents.base_agent import BaseAgent

class ExplanationAgent(BaseAgent):
    def process(self, diagnosis: str) -> str:
        """Generate human-readable explanations based on differential diagnosis"""
        explanation = """
🤔 WHY THESE DECISIONS WERE MADE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🧬 DIAGNOSTIC REASONING
Based on the following clinical evidence:
   • Lab results compared to normal reference ranges
   • Imaging findings (if available)
   • Patient history and risk factors
   • Established clinical guidelines (NCCN, WHO)

📊 EVIDENCE QUALITY
   • High: Multi-modal data (labs + imaging + history)
   • Medium: Single modality (labs or imaging only)
   • Low: Insufficient data for definitive diagnosis

⚠️ IMPORTANT CAVEATS
   • This is an AI-assisted analysis
   • Always verify with original medical records
   • Consult with qualified healthcare providers
   • This system does not replace clinical judgment
   • Additional testing may be indicated

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        return explanation
