"""
AvenixAI - Interactive Demo
Multi-Agent Medical Report Analysis System
Kaggle Vibecoding Capstone 2026

Run: python app.py
Then open: http://localhost:7860
"""

import re
import json
import gradio as gr
from typing import Dict, List
import time
from datetime import datetime

# Import components from our packages to ensure single-source-of-truth and compliance
from agents.orchestrator import AvenixOrchestrator
from security.anonymizer import Anonymizer

# ============================================================
# SYNTHETIC MEDICAL REPORTS (Public, No Copyright Issues)
# ============================================================

SYNTHETIC_REPORTS = {
    "Sample 1: Respiratory Symptoms": """
PATIENT: 52-year-old male
CHIEF COMPLAINT: Progressive shortness of breath, dry cough for 4 weeks
VITALS: BP 135/85, HR 92, Temp 37.8°C, O2 Sat 94%
LAB RESULTS:
- WBC: 14.2 x 10^9/L (elevated)
- Hemoglobin: 13.8 g/dL
- Platelets: 380 x 10^9/L
- CRP: 58 mg/L (elevated)
- ESR: 42 mm/hr
IMAGING: Chest X-ray shows right lower lobe consolidation with air bronchograms.
SMOKING: 45 pack-years
FAMILY HISTORY: Father - COPD
""",

    "Sample 2: Metabolic & Cardiac": """
PATIENT: 68-year-old female
CHIEF COMPLAINT: Chest discomfort on exertion, fatigue, lightheadedness
VITALS: BP 145/90, HR 78, Temp 36.8°C, BMI 31.2
LAB RESULTS:
- Fasting Glucose: 142 mg/dL (elevated)
- HbA1c: 7.8% (elevated)
- Total Cholesterol: 240 mg/dL
- LDL: 168 mg/dL
- HDL: 38 mg/dL
- Triglycerides: 215 mg/dL
- Troponin: Negative
ECG: Sinus rhythm, occasional PVCs, LVH criteria met
FAMILY HISTORY: Mother - Type 2 Diabetes, Brother - MI at 62
""",

    "Sample 3: Gastrointestinal": """
PATIENT: 45-year-old female
CHIEF COMPLAINT: Epigastric pain, nausea, early satiety for 2 months
VITALS: BP 120/75, HR 72, Temp 37.0°C
LAB RESULTS:
- Hgb: 10.2 g/dL (low)
- MCV: 72 fL (low)
- Ferritin: 8 ng/mL (low)
- Iron: 32 mcg/dL
- Total Iron Binding Capacity: 450 mcg/dL
- H. pylori antibody: Positive
IMAGING: Endoscopy shows gastric antral erythema, small ulceration
FAMILY HISTORY: Father - Peptic Ulcer Disease
DIETARY: Vegetarian for 10 years
""",

    "Sample 4: Neurological & Psychiatric": """
PATIENT: 29-year-old female
CHIEF COMPLAINT: Headaches, visual disturbances, difficulty concentrating
VITALS: BP 118/72, HR 66, Temp 36.6°C
LAB RESULTS:
- Vitamin B12: 185 pg/mL (low)
- Vitamin D: 12 ng/mL (low)
- TSH: 4.5 mIU/L (elevated)
- Free T4: 0.8 ng/dL
- Ferritin: 15 ng/mL (low)
NEUROLOGICAL: Normal cranial nerves, intact sensation, mild tremor
FAMILY HISTORY: Mother - Hashimoto's thyroiditis
SOCIAL: Vegan diet, works night shifts
"""
}

# ============================================================
# GRADIO UI
# ============================================================

def create_demo():
    """Create Gradio interface"""
    
    system = AvenixOrchestrator()
    
    def process_report(report_text, selected_preset, consent, patient_id):
        if not consent:
            return (
                "⚠️ Compliance Error: You must check the GDPR/HIPAA Consent box before processing data.",
                "⚠️ Analysis Refused",
                "❌ Error: Consent Missing"
            )
            
        if not patient_id or len(patient_id.strip()) < 3:
            return (
                "⚠️ Compliance Error: A valid Patient ID (at least 3 characters) is required to associate audit logs and support Right to Erasure.",
                "⚠️ Analysis Refused",
                "❌ Error: Patient ID Missing"
            )
            
        if selected_preset != "Custom Report" and selected_preset in SYNTHETIC_REPORTS:
            report_text = SYNTHETIC_REPORTS[selected_preset]
        
        if not report_text or len(report_text.strip()) < 10:
            return (
                "⚠️ Please enter a medical report or select a sample.",
                "⚠️ No report provided.",
                "❌ Error: Empty Report"
            )
        
        try:
            # Process using the fully-compliant pipeline
            result = system.process(
                medical_report=report_text,
                consent_granted=consent,
                patient_id=patient_id.strip(),
                user_id="doctor_demo_user"
            )
            
            return (
                result["diagnosis"],
                result["explanation"],
                f"✅ Processed successfully. Session history count: {result['history_count']}"
            )
        except Exception as e:
            return (
                f"⚠️ Error running pipeline: {str(e)}",
                "❌ Pipeline execution failed",
                "❌ System Error"
            )

    def export_data(patient_id):
        if not patient_id or len(patient_id.strip()) < 3:
            return "❌ Error: Please provide a valid Patient ID.", "No data found."
            
        data = system.export_patient_data(patient_id.strip())
        return "✅ GDPR Data Portability: Export completed.", json.dumps(data, indent=2)

    def purge_data(patient_id):
        if not patient_id or len(patient_id.strip()) < 3:
            return "❌ Error: Please provide a valid Patient ID.", ""
            
        purged = system.purge_patient_data(patient_id.strip())
        if purged:
            return "✅ GDPR Right to Erasure: All associated data and audit logs successfully purged.", ""
        else:
            return "ℹ️ No data or logs found for this Patient ID.", ""
    
    # Custom CSS
    css = """
    .gradio-container { max-width: 1200px; margin: auto; }
    h1 { text-align: center; color: #1a73e8; }
    .footer { text-align: center; margin-top: 20px; font-size: 14px; color: #666; }
    .consent-box { border: 1px solid #ffcc00; background-color: #fffdec; padding: 10px; border-radius: 5px; }
    """
    
    with gr.Blocks(title="AvenixAI - Medical AI Assistant", theme=gr.themes.Soft(), css=css) as demo:
        gr.HTML("""
        <div style="text-align: center; padding: 20px;">
            <h1>AvenixAI</h1>
            <p style="font-size: 18px; color: #444;">Multi-Agent Medical Report Analysis System</p>
            <p style="font-size: 14px; color: #666;"><i>HIPAA & GDPR Fully Compliant Edition</i></p>
        </div>
        """)
        
        with gr.Row():
            with gr.Column(scale=1):
                report_input = gr.Textbox(
                    label="📄 Medical Report",
                    placeholder="Paste a medical report here...",
                    lines=12,
                    value=SYNTHETIC_REPORTS["Sample 1: Respiratory Symptoms"]
                )
                
                preset_dropdown = gr.Dropdown(
                    choices=["Custom Report"] + list(SYNTHETIC_REPORTS.keys()),
                    label="📋 Load Sample Report",
                    value="Sample 1: Respiratory Symptoms"
                )
                
                patient_id_input = gr.Textbox(
                    label="🆔 Patient ID / Hash Key",
                    placeholder="Enter a unique patient code (e.g. PT-4820)",
                    value="PT-4820"
                )
                
                consent_chk = gr.Checkbox(
                    label="⚖️ GDPR & HIPAA Consent: I authorize the local de-identification and parsing of this medical text.",
                    value=True,
                    elem_classes=["consent-box"]
                )
                
                submit_btn = gr.Button("🚀 Analyze Report", variant="primary", size="lg")
                
                status = gr.Textbox(label="Status", value="Ready", interactive=False)
            
            with gr.Column(scale=2):
                with gr.Tab("🔬 Diagnosis"):
                    diagnosis_output = gr.Textbox(label="", lines=12, interactive=False)
                
                with gr.Tab("🤔 Explanation"):
                    explanation_output = gr.Textbox(label="", lines=12, interactive=False)
 
                with gr.Tab("🛡️ GDPR Compliance Controls (Erasure & Portability)"):
                    gr.Markdown("### User Data Management Portal")
                    with gr.Row():
                        export_btn = gr.Button("📥 Export Patient Data", variant="secondary")
                        purge_btn = gr.Button("🗑️ Purge Patient Data (Right to be Forgotten)", variant="stop")
                    
                    gdpr_status = gr.Textbox(label="GDPR Request Status", value="Idle", interactive=False)
                    gdpr_log_output = gr.Code(label="Exported JSON Data", language="json", interactive=False)
        
        gr.HTML("""
        <div class="footer">
            <p>🔒 <b>Compliance Details:</b> Safe Harbor 18-point redaction is performed locally before processing. Audit logs are persisted in a local-only file (security/audit.log). No cloud API calls are made.</p>
            <p>Built for Kaggle Vibecoding Capstone 2026</p>
        </div>
        """)
        
        # Wire up events
        preset_dropdown.change(
            fn=lambda x: SYNTHETIC_REPORTS.get(x, ""),
            inputs=preset_dropdown,
            outputs=report_input
        )
        
        submit_btn.click(
            fn=process_report,
            inputs=[report_input, preset_dropdown, consent_chk, patient_id_input],
            outputs=[diagnosis_output, explanation_output, status]
        )

        export_btn.click(
            fn=export_data,
            inputs=[patient_id_input],
            outputs=[gdpr_status, gdpr_log_output]
        )

        purge_btn.click(
            fn=purge_data,
            inputs=[patient_id_input],
            outputs=[gdpr_status, gdpr_log_output]
        )
    
    return demo

# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    demo = create_demo()
    demo.launch(
        share=False,
        debug=False
    )
