# NEXUS CARE - Healthcare Coordination Superhero Agent

A comprehensive AI agent for healthcare coordination, patient triage, and agent-to-agent collaboration using FHIR standards.

## 🦸‍♂️ Superhero Powers

- **OmniCoord**: Care coordination across providers with FHIR CarePlan + Task
- **TriageX**: Intelligent patient triage using ESI/CTAS algorithms
- **AgentLink**: A2A collaboration hub for multi-agent workflows
- **FHIRSense**: FHIR R4 integration with 13+ resource types
- **AlertPulse**: Real-time patient monitoring and critical alerts

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Internet connection for FHIR sandbox

### Installation
```bash
pip install -r requirements.txt
```

### Run Demo
```bash
python nexus_care_agent.py
```

This will demonstrate:
- Patient triage assessment
- FHIR resource creation
- Care coordination workflows
- A2A message routing

## 📋 Workflows

### Patient Triage
```python
from nexus_care_agent import NexusCare

agent = NexusCare()
result = agent.process_patient_arrival({
    "patient_id": "P001",
    "chief_complaint": "Severe chest pain",
    "vital_signs": {"heart_rate": 110, "systolic_bp": 140},
    "pain_scale": 8,
    "associated_symptoms": ["shortness_of_breath"]
})
```

### Care Coordination
```python
coord_result = agent.coordinate_care_workflow({
    "action": "specialist_consult",
    "patient_id": "P001",
    "specialty": "cardiology",
    "urgency": "urgent"
})
```

## 🏥 FHIR Integration

Connects to HAPI FHIR R4 sandbox at `http://hapi.fhir.org/baseR4`

Supported resources:
- Patient
- Encounter
- CarePlan
- Task
- And more...

## 🤝 A2A Collaboration

Communicates with specialized agents:
- Lab Agent
- Pharmacy Agent
- Scheduling Agent
- Insurance Agent
- Dispatch Agent
- Specialist Agent

## 📊 Architecture

```
┌─────────────────┐    ┌─────────────────┐
│   NEXUS CARE    │────│   FHIR Server   │
│     Agent       │    │  (HAPI FHIR)   │
└─────────────────┘    └─────────────────┘
         │
         ├── TriageX (ESI/CTAS)
         ├── OmniCoord (Care Plans)
         ├── AgentLink (A2A Hub)
         ├── FHIRSense (FHIR Ops)
         └── AlertPulse (Monitoring)
```

## 🏆 Hackathon Deployment

1. Copy system prompt to Prompt Opinion Agent Builder
2. Fill Agent Card metadata
3. Connect FHIR sandbox
4. Test A2A message routing
5. Record demo video

## 📁 Files

- `nexus_care_agent.py` - Main agent implementation
- `fhir_connector.py` - FHIR R4 integration
- `nexus_care_prompt.md` - System prompt for agent builders
- `requirements.txt` - Python dependencies
- `README.md` - This documentation

## 🔧 Configuration

The agent uses these default settings:
- FHIR Base URL: `http://hapi.fhir.org/baseR4`
- A2A Message Format: JSON with SHARP context
- Triage Algorithm: ESI/CTAS combined

## 📈 Demo Output

When you run the demo, you'll see:
- Patient triage assessment with acuity level
- FHIR resource creation confirmations
- Care coordination handoffs
- A2A message routing
- Alert generation for critical vitals

## 🛡️ Compliance

- HIPAA-compliant patient data handling
- FHIR R4 standard compliance
- Secure A2A communication protocols

---

**Built for healthcare coordination excellence** 🏥🤖