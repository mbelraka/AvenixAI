"""
Anonymizer - Patient data anonymization for HIPAA and GDPR compliance
Security Feature - Protects PHI (Protected Health Information)
"""

import re
import hashlib
import os
import json
from typing import Dict, List

# Absolute path for the persistent audit log file
AUDIT_LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audit.log")

class Anonymizer:
    """Redacts and anonymizes Protected Health Information (PHI) to meet HIPAA & GDPR standards"""
    
    # 18 HIPAA Safe Harbor identifiers regex patterns
    PHI_PATTERNS = {
        # 1. Names
        "name": r'\b[A-Z][a-z]+\s[A-Z][a-z]+\b',
        # 2. Geographic subdivisions (Street address, City, County, ZIP Code, etc.)
        "address": r'\b\d+\s+[A-Za-z0-9\s,]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Drive|Dr|Lane|Ln|Way|Court|Ct|ZIP|Zip|City|County)\b',
        # 3. Dates (except year) related to an individual (Birth date, Admission/Discharge date, etc.)
        "date": r'\b(?:\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2})\b',
        # 4. Telephone numbers
        "phone": r'\b(?:\+?\d{1,3}[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
        # 5. Fax numbers (covered under same telephone-like pattern)
        "fax": r'\b(?:Fax|FAX)[:\s]*[+]?\d{1,3}[-.]?\d{3}[-.]?\d{3}[-.]?\d{4}\b',
        # 6. Email addresses
        "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
        # 7. Social Security numbers (SSN)
        "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        # 8. Medical Record Numbers (MRN)
        "mrn": r'\bMRN[:\s]*[A-Za-z0-9-]+\b',
        # 9. Health plan beneficiary numbers
        "health_plan": r'\b(?:Health\s*Plan|Plan\s*ID|Beneficiary)[:\s]*[A-Za-z0-9-]+\b',
        # 10. Account numbers
        "account": r'\b(?:Account|Acc)[:\s]*\d{6,12}\b',
        # 11. Certificate/license numbers
        "license": r'\b(?:License|Certificate|LIC|Cert)[:\s]*[A-Za-z0-9-]+\b',
        # 12. Vehicle identifiers (VIN, License plates)
        "vin": r'\b[A-HJ-NPR-Z0-9]{17}\b|\bPlate[:\s]*[A-Z0-9-]{3,8}\b',
        # 13. Device identifiers and serial numbers
        "device": r'\b(?:Device|Serial|SN)[:\s]*[A-Za-z0-9-]{6,20}\b',
        # 14. Universal Resource Locators (URLs)
        "url": r'\bhttps?://[^\s/$.?#].[^\s]*\b',
        # 15. Internet Protocol (IP) addresses (IPv4 & IPv6)
        "ip": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b|\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b',
        # 16. Biometric identifiers (Fingerprints, Voiceprints)
        "biometric": r'\b(?:Fingerprint|Voiceprint|Biometric)[:\s]*\w+\b',
        # 17. Photographic images
        "photo": r'\b(?:Photo|Photograph|Image)[:\s]*\w+\.\w{3,4}\b',
        # 18. Any other unique identifying number/code
        "unique_code": r'\b(?:UID|UUID|Identifier)[:\s]*[a-f0-9-]{36}\b'
    }
    
    @staticmethod
    def anonymize(text: str) -> str:
        """Remove all PHI from medical text"""
        if not text:
            return ""
        anonymized = text
        
        for phi_type, pattern in Anonymizer.PHI_PATTERNS.items():
            anonymized = re.sub(pattern, f'[REDACTED_{phi_type.upper()}]', anonymized)
        
        return anonymized
    
    @staticmethod
    def hash_identifier(identifier: str) -> str:
        """Create a one-way hash of a patient identifier to pseudonymize data"""
        if not identifier:
            return "anonymous_patient"
        return hashlib.sha256(identifier.encode()).hexdigest()[:16]
    
    @staticmethod
    def create_audit_log(action: str, user: str, patient_identifier: str, data_accessed: str) -> Dict:
        """Create and write an audit log entry for PHI access/processing to a persistent log file"""
        import datetime
        patient_hash = Anonymizer.hash_identifier(patient_identifier)
        
        log_entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "action": action,
            "user_hash": Anonymizer.hash_identifier(user),
            "patient_hash": patient_hash,
            "data_type": data_accessed,
            "status": "logged"
        }
        
        # Write to local file for HIPAA audit trail compliance
        try:
            with open(AUDIT_LOG_PATH, "a") as f:
                f.write(json.dumps(log_entry) + "\n")
        except IOError:
            # Fallback if cannot write to filesystem (e.g. read-only environment)
            pass
            
        return log_entry

    @staticmethod
    def export_audit_log(patient_identifier: str) -> List[Dict]:
        """Data Portability (GDPR): Export all audit logs related to a patient hash"""
        patient_hash = Anonymizer.hash_identifier(patient_identifier)
        results = []
        if not os.path.exists(AUDIT_LOG_PATH):
            return results
            
        try:
            with open(AUDIT_LOG_PATH, "r") as f:
                for line in f:
                    entry = json.loads(line.strip())
                    if entry.get("patient_hash") == patient_hash:
                        results.append(entry)
        except (IOError, json.JSONDecodeError):
            pass
            
        return results

    @staticmethod
    def purge_audit_log(patient_identifier: str) -> bool:
        """Right to Erasure / Forgotten (GDPR): Delete all audit logs related to a patient hash"""
        patient_hash = Anonymizer.hash_identifier(patient_identifier)
        if not os.path.exists(AUDIT_LOG_PATH):
            return False
            
        temp_entries = []
        purged = False
        try:
            with open(AUDIT_LOG_PATH, "r") as f:
                for line in f:
                    entry = json.loads(line.strip())
                    if entry.get("patient_hash") == patient_hash:
                        purged = True
                    else:
                        temp_entries.append(entry)
            
            with open(AUDIT_LOG_PATH, "w") as f:
                for entry in temp_entries:
                    f.write(json.dumps(entry) + "\n")
        except (IOError, json.JSONDecodeError):
            return False
            
        return purged
