"""
AvenixAI Orchestrator - Coordinates all agents (Diagnosis & Explanation only)
Multi-Agent System (ADK) - Course Concept #1
"""

from agents.report_parser import ReportParserAgent
from agents.diagnosis_agent import DiagnosisAgent
from agents.xai_agent import ExplanationAgent
from security.anonymizer import Anonymizer
from datetime import datetime
from typing import Dict, List

from agents.base_agent import BaseAgent

class AvenixOrchestrator:
    def __init__(
        self,
        parser: BaseAgent = None,
        diagnoser: BaseAgent = None,
        explainer: BaseAgent = None
    ):
        self.parser = parser or ReportParserAgent()
        self.diagnoser = diagnoser or DiagnosisAgent()
        self.explainer = explainer or ExplanationAgent()
        self.history = []  # Session history buffer (in-memory)
    
    def process(self, medical_report: str, consent_granted: bool = False, patient_id: str = "anonymous", user_id: str = "doctor_user") -> dict:
        """Processes the medical report through parser, diagnosis, and explanation agents.
        
        Requires explicit consent_granted=True for HIPAA/GDPR compliance.
        Anonymizes the input report first before passing to downstream agents.
        """
        # GDPR / HIPAA Consent verification
        if not consent_granted:
            raise PermissionError("HIPAA/GDPR compliance violation: Explicit patient consent is required to process medical data.")
        
        # 1. Anonymize/De-identify report (HIPAA Safe Harbor)
        anonymized_report = Anonymizer.anonymize(medical_report)
        
        # Create persistent audit log entry (HIPAA Audit Controls)
        Anonymizer.create_audit_log(
            action="process_report",
            user=user_id,
            patient_identifier=patient_id,
            data_accessed="medical_report"
        )
        
        # 2. Parse the anonymized report
        parsed = self.parser.process(anonymized_report)
        
        # 3. Generate diagnosis from parsed data
        diagnosis = self.diagnoser.process(parsed)
        
        # 4. Explain decisions (XAI - Course Concept #3)
        explanation = self.explainer.process(diagnosis)
        
        # Save in-memory history with hashed patient identifier
        patient_hash = Anonymizer.hash_identifier(patient_id)
        history_entry = {
            "timestamp": datetime.now().isoformat(),
            "patient_hash": patient_hash,
            "diagnosis": diagnosis,
            "explanation": explanation
        }
        self.history.append(history_entry)
        
        return {
            "parsed": parsed,
            "diagnosis": diagnosis,
            "explanation": explanation,
            "history_count": len(self.history)
        }

    def export_patient_data(self, patient_id: str) -> Dict:
        """Data Portability (GDPR): Export patient logs and session history"""
        patient_hash = Anonymizer.hash_identifier(patient_id)
        
        # Gather in-memory history matching patient hash
        matching_history = [h for h in self.history if h.get("patient_hash") == patient_hash]
        
        # Gather persistent audit logs matching patient hash
        audit_logs = Anonymizer.export_audit_log(patient_id)
        
        return {
            "patient_id_hash": patient_hash,
            "session_history": matching_history,
            "audit_logs": audit_logs
        }

    def purge_patient_data(self, patient_id: str) -> bool:
        """Right to Erasure (GDPR): Wipe patient records from memory and persistent audit logs"""
        patient_hash = Anonymizer.hash_identifier(patient_id)
        
        # Clear in-memory history
        initial_history_len = len(self.history)
        self.history = [h for h in self.history if h.get("patient_hash") != patient_hash]
        memory_purged = len(self.history) < initial_history_len
        
        # Clear persistent audit log
        persistent_purged = Anonymizer.purge_audit_log(patient_id)
        
        return memory_purged or persistent_purged
