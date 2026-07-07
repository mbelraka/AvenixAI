"""
AvenixAI: Multi-Agent System for Medical Report Analysis
Agents for Good - Kaggle Vibecoding Capstone 2026
"""

import os
from agents.orchestrator import AvenixOrchestrator

def main():
    # Initialize the orchestrator
    system = AvenixOrchestrator()
    
    # Sample medical report
    sample_report = """
    PATIENT: 45-year-old female
    CHIEF COMPLAINT: Persistent cough, weight loss, fatigue for 3 months
    VITALS: BP 130/85, HR 88, Temp 37.2°C
    LAB RESULTS:
    - WBC: 12.5 x 10^9/L (elevated)
    - Hemoglobin: 10.2 g/dL (low)
    - Platelets: 450 x 10^9/L
    - CRP: 45 mg/L (elevated)
    IMAGING: Chest X-ray shows right upper lobe opacity with irregular margins.
    FAMILY HISTORY: Mother - breast cancer (age 52)
    SMOKING: 20 pack-years
    """
    
    # Run the agent pipeline with compliance settings (consent granted)
    result = system.process(sample_report, consent_granted=True, patient_id="PT-9843")
    
    # Display results
    print("\n" + "="*60)
    print("AVENIXAI - MEDICAL INSIGHTS")
    print("="*60)
    print("\n[PARSED REPORT]")
    print(result["parsed"])
    print("\n[DIAGNOSIS]")
    print(result["diagnosis"])
    print("\n[EXPLANATION]")
    print(result["explanation"])

if __name__ == "__main__":
    main()
