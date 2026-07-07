# 🏥 AvenixAI

## Multi-Agent Medical Report Analysis System

### Agents for Good - Kaggle Vibecoding Capstone 2026

---

## 📋 Overview

AvenixAI is a **multi-agent medical intelligence system** designed to analyze medical reports and provide differential diagnoses and explanations. It implements a clean, SOLID architecture utilizing specialized agents working in a modular pipeline:

1. **Report Parser Agent** - Extracts structured clinical data (vitals, labs, symptoms, imaging findings) from medical text.
2. **Diagnosis Agent** - Generates differential diagnoses, urgency level assessments, and highlights key clinical findings.
3. **XAI Agent** - Provides transparent, human-readable explanations of the diagnostic reasoning and details the quality of clinical evidence.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                 USER INPUT (Medical Report)                 │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  ⚖️ GDPR CONSENT CHECK + HIPAA ANONYMIZATION (Safe Harbor) │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   ORCHESTRATOR AGENT                        │
│            (Routes to appropriate specialists)              │
└──────────────┬──────────────────┬───────────────────────────┘
               ▼                  ▼
┌──────────────────────┐ ┌──────────────────────┐
│  REPORT PARSER AGENT │ │   DIAGNOSIS AGENT    │
│  (PDF/Text parsing)  │ │  (Rules-based logic) │
└──────────────────────┘ └──────────────────────┘
               │                  │
               └────────┬─────────┘
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                XAI EXPLANATION AGENT                        │
│         (Transparent decision-making rationale)             │
└────────────────────────┬────────────────────────────────────┘
                         ▼
┌─────────────────────────────────────────────────────────────┐
│        📋 AUDIT LOG (security/audit.log - JSONL)           │
└─────────────────────────────────────────────────────────────┐
```

---

## 🚀 Course Concepts Demonstrated

| Concept | File | Implementation Details |
|---------|------|------------------------|
| **Multi-Agent System (ADK)** | `agents/orchestrator.py` | Pipeline coordinating parser, diagnoser, and explanation agents |
| **SOLID Principles** | `agents/base_agent.py` | Unified `BaseAgent` abstract interface (LSP) and dependency injection in Orchestrator (DIP/OCP) |
| **MCP Servers** | `mcp_servers/pdf_server.py` | Tool integration for PDF parsing |
| **Security Features** | `security/anonymizer.py` | 18-point HIPAA Safe Harbor + GDPR compliance |
| **Deployability** | `main.py` | Single entry point, zero external runtime API dependencies |

---

## 🔒 HIPAA & GDPR Compliance

### HIPAA Safe Harbor De-Identification (18 Identifiers)

All incoming medical text is automatically redacted for the following identifiers before any agent processing:

| # | Identifier Type | Pattern |
|---|----------------|---------|
| 1 | Names | First Last name patterns |
| 2 | Geographic data | Street addresses, ZIP codes |
| 3 | Dates | DOB, admission, discharge (except year) |
| 4 | Telephone numbers | All phone formats |
| 5 | Fax numbers | Fax-labeled numbers |
| 6 | Email addresses | Standard email patterns |
| 7 | Social Security Numbers | XXX-XX-XXXX format |
| 8 | Medical Record Numbers | MRN-prefixed identifiers |
| 9 | Health Plan Numbers | Plan/Beneficiary IDs |
| 10 | Account Numbers | 6-12 digit account codes |
| 11 | Certificate/License Numbers | License/Cert-prefixed IDs |
| 12 | Vehicle Identifiers | VINs and license plates |
| 13 | Device Identifiers | Device/Serial number patterns |
| 14 | URLs | HTTP/HTTPS links |
| 15 | IP Addresses | IPv4 and IPv6 |
| 16 | Biometric Identifiers | Fingerprint/Voiceprint references |
| 17 | Photographic Images | Photo file references |
| 18 | Unique Identifying Codes | UUIDs and UIDs |

### GDPR Compliance Controls

| Requirement | Implementation |
|-------------|---------------|
| **Consent** | Explicit checkbox required before processing (`consent_granted` parameter) |
| **Data Portability** | `export_patient_data()` exports all session history & audit logs as JSON |
| **Right to Erasure** | `purge_patient_data()` deletes all in-memory records and persistent audit entries |
| **Pseudonymization** | All patient IDs are SHA-256 hashed before storage |
| **Audit Trail** | Persistent JSONL audit log at `security/audit.log` |
| **Data Minimization** | Only de-identified data is processed by agents |
| **Local Processing** | Zero cloud dependencies — all data stays on-device |

---

## 📦 Installation & Setup

```bash
git clone https://github.com/yourusername/avenix-ai.git
cd avenix-ai
python main.py
```

### Interactive Demo (Gradio UI)

```bash
pip install gradio
python app.py
# Open http://localhost:7860
```

---

## 🧪 Running Tests

```bash
python -m unittest tests.test_agents -v
# 22 tests covering agents, compliance, dependency injection, and GDPR controls
```

---

## 📄 License

CC-BY 4.0 - Open source for healthcare innovation

---

## 🙏 Acknowledgments

Built for Kaggle Vibecoding Agents Capstone 2026
