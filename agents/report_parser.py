from agents.base_agent import BaseAgent
from typing import Dict
import re

class ReportParserAgent(BaseAgent):
    def process(self, report_text: str) -> Dict:
        """Parse medical report into structured fields"""
        parsed = {
            "patient_info": {},
            "vitals": {},
            "lab_results": {},
            "symptoms": [],
            "imaging": [],
            "history": {},
            "risk_factors": []
        }
        
        # Demographics
        age_match = re.search(r'(\d+)-year-old', report_text, re.IGNORECASE)
        if age_match:
            parsed["patient_info"]["age"] = age_match.group(1)
        
        gender_match = re.search(r'(male|female)', report_text, re.IGNORECASE)
        if gender_match:
            parsed["patient_info"]["gender"] = gender_match.group(1).lower()
        
        # Vitals
        bp_match = re.search(r'BP\s*(\d+)/(\d+)', report_text)
        if bp_match:
            parsed["vitals"]["blood_pressure"] = f"{bp_match.group(1)}/{bp_match.group(2)}"
        
        hr_match = re.search(r'HR\s*(\d+)', report_text)
        if hr_match:
            parsed["vitals"]["heart_rate"] = hr_match.group(1)
            
        temp_match = re.search(r'Temp\s*([\d.]+)°?C?', report_text)
        if temp_match:
            parsed["vitals"]["temperature"] = temp_match.group(1)
        
        # Labs
        wbc_match = re.search(r'WBC.*?([\d.]+)', report_text)
        if wbc_match:
            parsed["lab_results"]["wbc"] = wbc_match.group(1)
        
        hgb_match = re.search(r'(?:Hemoglobin|Hgb).*?([\d.]+)', report_text)
        if hgb_match:
            parsed["lab_results"]["hemoglobin"] = hgb_match.group(1)
            
        glucose_match = re.search(r'(?:Fasting Glucose|Glucose).*?([\d.]+)', report_text)
        if glucose_match:
            parsed["lab_results"]["glucose"] = glucose_match.group(1)
        
        hba1c_match = re.search(r'HbA1c.*?([\d.]+)', report_text)
        if hba1c_match:
            parsed["lab_results"]["hba1c"] = hba1c_match.group(1)
            
        crp_match = re.search(r'CRP.*?([\d.]+)', report_text)
        if crp_match:
            parsed["lab_results"]["crp"] = crp_match.group(1)
        
        # Symptoms
        symptom_list = ["cough", "shortness of breath", "fatigue", "weight loss",
                       "nausea", "pain", "headache", "dizziness", "chest pain",
                       "lightheadedness", "discomfort"]
        for symptom in symptom_list:
            if symptom in report_text.lower():
                parsed["symptoms"].append(symptom)
        
        # Imaging
        imaging_match = re.search(r'IMAGING.*?[:](.*?)(?=\n|$)', report_text, re.IGNORECASE)
        if imaging_match:
            parsed["imaging"].append(imaging_match.group(1).strip())
        
        # Risk factors
        if "smoking" in report_text.lower():
            parsed["risk_factors"].append("smoking")
        if "diabetes" in report_text.lower():
            parsed["risk_factors"].append("diabetes")
        if "hypertension" in report_text.lower():
            parsed["risk_factors"].append("hypertension")
        
        return parsed
