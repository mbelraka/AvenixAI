from agents.base_agent import BaseAgent
from typing import Dict, List

class DiagnosisAgent(BaseAgent):
    def process(self, parsed: Dict) -> str:
        """Generate differential diagnoses based on findings"""
        diagnoses = []
        findings = []
        urgency = "LOW"
        
        # Infection/Inflammation
        if "wbc" in parsed.get("lab_results", {}):
            wbc = float(parsed["lab_results"]["wbc"])
            if wbc > 11.0:
                findings.append(f"Elevated WBC: {wbc} x 10⁹/L (normal: 4.0-11.0)")
                diagnoses.append("Possible infection or inflammation")
                urgency = "MEDIUM"
            elif wbc < 4.0:
                findings.append(f"Low WBC: {wbc} x 10⁹/L (normal: 4.0-11.0)")
                diagnoses.append("Possible viral infection or bone marrow suppression")
        
        # Anemia
        if "hemoglobin" in parsed.get("lab_results", {}):
            hgb = float(parsed["lab_results"]["hemoglobin"])
            if hgb < 12.0:
                findings.append(f"Low Hemoglobin: {hgb} g/dL (normal: 12.0-15.5)")
                diagnoses.append("Anemia - requires further investigation")
                urgency = "MEDIUM"
        
        # Diabetes
        if "glucose" in parsed.get("lab_results", {}):
            glucose = float(parsed["lab_results"]["glucose"])
            if glucose > 126:
                findings.append(f"Elevated Fasting Glucose: {glucose} mg/dL (normal: <100)")
                diagnoses.append("Possible Type 2 Diabetes Mellitus")
                urgency = "HIGH"
        
        if "hba1c" in parsed.get("lab_results", {}):
            hba1c = float(parsed["lab_results"]["hba1c"])
            if hba1c > 6.5:
                findings.append(f"Elevated HbA1c: {hba1c}% (normal: <5.7%)")
                if not any("diabetes" in d.lower() for d in diagnoses):
                    diagnoses.append("Type 2 Diabetes Mellitus - confirmed by HbA1c")
                    urgency = "HIGH"
        
        # Imaging abnormalities
        for img in parsed.get("imaging", []):
            if any(w in img.lower() for w in ["opacity", "mass", "nodule", "consolidation"]):
                findings.append(f"Imaging finding: {img}")
                diagnoses.append("Suspicious pulmonary finding - recommend follow-up")
                urgency = "HIGH"
        
        # Risk factors
        if "smoking" in parsed.get("risk_factors", []):
            findings.append("Smoking history → increased risk of pulmonary/cardiac pathology")
        
        if not diagnoses:
            diagnoses.append("No significant abnormalities detected")
        
        # Build output
        output = "🔬 DIFFERENTIAL DIAGNOSIS\n"
        output += "=" * 40 + "\n\n"
        
        for i, dx in enumerate(diagnoses, 1):
            output += f"{i}. {dx}\n"
        
        output += f"\n⚠️ URGENCY LEVEL: {urgency}\n"
        output += "\n📋 KEY FINDINGS:\n"
        for f in findings[:6]:
            output += f"   • {f}\n"
        
        if not findings:
            output += "   • No significant abnormalities detected\n"
        
        return output
