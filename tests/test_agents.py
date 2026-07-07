"""
Tests for AvenixAI Agent System (GDPR & HIPAA Compliance Edition)
"""

import unittest
import sys
import os
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.report_parser import ReportParserAgent
from agents.diagnosis_agent import DiagnosisAgent
from agents.xai_agent import ExplanationAgent
from agents.orchestrator import AvenixOrchestrator
from security.anonymizer import Anonymizer, AUDIT_LOG_PATH


class TestReportParser(unittest.TestCase):
    def setUp(self):
        self.parser = ReportParserAgent()
        self.sample_report = """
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
    
    def test_extract_age(self):
        result = self.parser.process(self.sample_report)
        self.assertEqual(result["patient_info"]["age"], "45")
    
    def test_extract_gender(self):
        result = self.parser.process(self.sample_report)
        self.assertEqual(result["patient_info"]["gender"], "female")
    
    def test_extract_vitals(self):
        result = self.parser.process(self.sample_report)
        self.assertEqual(result["vitals"]["blood_pressure"], "130/85")
        self.assertEqual(result["vitals"]["heart_rate"], "88")
    
    def test_extract_labs(self):
        result = self.parser.process(self.sample_report)
        self.assertEqual(result["lab_results"]["wbc"], "12.5")
        self.assertEqual(result["lab_results"]["hemoglobin"], "10.2")
        self.assertEqual(result["lab_results"]["crp"], "45")
    
    def test_extract_symptoms(self):
        result = self.parser.process(self.sample_report)
        self.assertIn("cough", result["symptoms"])
        self.assertIn("fatigue", result["symptoms"])
        self.assertIn("weight loss", result["symptoms"])
    
    def test_extract_imaging(self):
        result = self.parser.process(self.sample_report)
        self.assertTrue(len(result["imaging"]) > 0)
    
    def test_extract_risk_factors(self):
        result = self.parser.process(self.sample_report)
        self.assertIn("smoking", result["risk_factors"])


class TestDiagnosisAgent(unittest.TestCase):
    def setUp(self):
        self.agent = DiagnosisAgent()
    
    def test_elevated_wbc_diagnosis(self):
        parsed = {"lab_results": {"wbc": "12.5"}, "imaging": [], "risk_factors": []}
        result = self.agent.process(parsed)
        self.assertIn("infection", result.lower())
    
    def test_anemia_diagnosis(self):
        parsed = {"lab_results": {"hemoglobin": "10.2"}, "imaging": [], "risk_factors": []}
        result = self.agent.process(parsed)
        self.assertIn("anemia", result.lower())
    
    def test_imaging_finding(self):
        parsed = {"lab_results": {}, "imaging": ["right upper lobe opacity"], "risk_factors": []}
        result = self.agent.process(parsed)
        self.assertIn("pulmonary", result.lower())
    
    def test_no_findings(self):
        parsed = {"lab_results": {}, "imaging": [], "risk_factors": []}
        result = self.agent.process(parsed)
        self.assertIn("no significant", result.lower())


class TestExplanationAgent(unittest.TestCase):
    def setUp(self):
        self.agent = ExplanationAgent()
    
    def test_explanation_generated(self):
        result = self.agent.process("Elevated WBC, hemoglobin low")
        self.assertIn("WHY THESE DECISIONS", result)
        self.assertIn("IMPORTANT CAVEATS", result)


class TestOrchestrator(unittest.TestCase):
    def setUp(self):
        self.orchestrator = AvenixOrchestrator()
    
    def test_full_pipeline(self):
        report = """
        PATIENT: 45-year-old female
        VITALS: BP 130/85, HR 88
        LAB RESULTS:
        - WBC: 12.5 x 10^9/L
        - Hemoglobin: 10.2 g/dL
        IMAGING: Chest X-ray shows opacity.
        SMOKING: 20 pack-years
        """
        # Test that pipeline executes with consent
        result = self.orchestrator.process(report, consent_granted=True, patient_id="test_patient")
        self.assertIn("parsed", result)
        self.assertIn("diagnosis", result)
        self.assertIn("explanation", result)
        
    def test_pipeline_consent_requirement(self):
        # Should raise PermissionError when consent is not granted
        with self.assertRaises(PermissionError):
            self.orchestrator.process("PATIENT: 30-year-old male", consent_granted=False)
            
    def test_pipeline_returns_dict(self):
        result = self.orchestrator.process("PATIENT: 30-year-old male", consent_granted=True)
        self.assertIsInstance(result, dict)

    def test_orchestrator_dependency_injection(self):
        from agents.base_agent import BaseAgent
        
        # Create a mock parser agent inheriting from BaseAgent
        class MockParser(BaseAgent):
            def process(self, text):
                return {"mocked": True}
                
        # Inject the mock parser into the orchestrator
        custom_orchestrator = AvenixOrchestrator(parser=MockParser())
        
        result = custom_orchestrator.process("PATIENT: 30-year-old male", consent_granted=True)
        # Verify the orchestrator used the injected parser
        self.assertEqual(result["parsed"], {"mocked": True})


class TestAnonymizer(unittest.TestCase):
    def test_ssn_redaction(self):
        text = "Patient SSN: 123-45-6789"
        result = Anonymizer.anonymize(text)
        self.assertNotIn("123-45-6789", result)
        self.assertIn("[REDACTED_SSN]", result)
    
    def test_phone_redaction(self):
        text = "Contact: 555-123-4567"
        result = Anonymizer.anonymize(text)
        self.assertNotIn("555-123-4567", result)
        self.assertIn("[REDACTED_PHONE]", result)
        
    def test_ip_redaction(self):
        text = "IP Address is 192.168.1.50 or 2001:db8:85a3:8d3:1319:8a2e:370:7348"
        result = Anonymizer.anonymize(text)
        self.assertNotIn("192.168.1.50", result)
        self.assertNotIn("2001:db8:85a3:8d3:1319:8a2e:370:7348", result)
        self.assertIn("[REDACTED_IP]", result)
        
    def test_url_redaction(self):
        text = "Check http://example.com/patient-file for more."
        result = Anonymizer.anonymize(text)
        self.assertNotIn("http://example.com/patient-file", result)
        self.assertIn("[REDACTED_URL]", result)
    
    def test_hash_identifier(self):
        hash1 = Anonymizer.hash_identifier("patient123")
        hash2 = Anonymizer.hash_identifier("patient123")
        self.assertEqual(hash1, hash2)  # Deterministic
        self.assertNotEqual(hash1, "patient123")  # Pseudonymized
    
    def test_audit_log_and_gdpr_controls(self):
        patient_id = "PATIENT-XYZ-123"
        user = "Dr. Alice"
        
        # 1. Create audit log entry
        log = Anonymizer.create_audit_log("read", user, patient_id, "lab_results")
        self.assertIn("timestamp", log)
        self.assertEqual(log["action"], "read")
        self.assertEqual(log["status"], "logged")
        
        # 2. Test GDPR Data Portability (export)
        exported = Anonymizer.export_audit_log(patient_id)
        self.assertTrue(len(exported) >= 1)
        self.assertEqual(exported[-1]["action"], "read")
        
        # 3. Test GDPR Right to Erasure (purge)
        purged = Anonymizer.purge_audit_log(patient_id)
        self.assertTrue(purged)
        
        # Exporting after purge should return empty list
        post_purge_exported = Anonymizer.export_audit_log(patient_id)
        self.assertEqual(len(post_purge_exported), 0)


if __name__ == "__main__":
    unittest.main()
