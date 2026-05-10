#!/usr/bin/env python3
"""
NEXUS CARE - Healthcare Coordination Superhero Agent
Main implementation with triage, coordination, and A2A capabilities
"""

import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from enum import Enum
from dataclasses import dataclass
from fhir_connector import FHIRConnector

class AcuityLevel(Enum):
    """ESI/CTAS Acuity Levels"""
    LEVEL_1 = 1  # Immediate, life-threatening
    LEVEL_2 = 2  # Emergency, high risk
    LEVEL_3 = 3  # Urgent, moderate risk
    LEVEL_4 = 4  # Less urgent, low risk
    LEVEL_5 = 5  # Non-urgent, minimal risk

@dataclass
class PatientSymptom:
    """Patient symptom data"""
    chief_complaint: str
    vital_signs: Dict[str, Any]
    pain_scale: int
    duration: str
    associated_symptoms: List[str]

@dataclass
class TriageResult:
    """Triage assessment result"""
    acuity_level: AcuityLevel
    recommended_action: str
    estimated_wait_time: str
    required_resources: List[str]

class AgentLink:
    """A2A Collaboration Hub"""

    def __init__(self):
        self.agents = {
            "lab": {"endpoint": "lab_agent", "capabilities": ["blood_tests", "diagnostics"]},
            "pharmacy": {"endpoint": "pharmacy_agent", "capabilities": ["medication", "prescription"]},
            "scheduling": {"endpoint": "scheduling_agent", "capabilities": ["appointments", "calendar"]},
            "insurance": {"endpoint": "insurance_agent", "capabilities": ["coverage", "claims"]},
            "dispatch": {"endpoint": "dispatch_agent", "capabilities": ["emergency", "transport"]},
            "specialist": {"endpoint": "specialist_agent", "capabilities": ["referral", "consultation"]}
        }

    def send_message(self, target_agent: str, message: Dict[str, Any]) -> Dict[str, Any]:
        """Send A2A message with SHARP context"""
        if target_agent not in self.agents:
            return {"error": f"Unknown agent: {target_agent}"}

        # Simulate A2A message sending
        print(f"📤 Sending message to {target_agent}: {message.get('action', 'unknown')}")
        return {
            "status": "sent",
            "target": target_agent,
            "timestamp": datetime.now().isoformat(),
            "message_id": f"msg_{int(time.time())}"
        }

    def coordinate_care_handoff(self, patient_id: str, from_provider: str, to_provider: str) -> Dict[str, Any]:
        """Coordinate care handoff between providers"""
        handoff_message = {
            "action": "care_handoff",
            "patient_id": patient_id,
            "from_provider": from_provider,
            "to_provider": to_provider,
            "timestamp": datetime.now().isoformat(),
            "context": "SHARP_COORDINATION"
        }

        return self.send_message(to_provider, handoff_message)

class TriageX:
    """Intelligent Patient Triage Engine"""

    def assess_acuity(self, symptoms: PatientSymptom) -> TriageResult:
        """Apply ESI/CTAS algorithm to determine acuity level"""

        # ESI Algorithm logic
        score = 5  # Default to lowest acuity

        # Level 1: Immediate life-threatening conditions
        critical_symptoms = ["cardiac_arrest", "respiratory_failure", "severe_trauma", "unconscious"]
        if any(symptom.lower() in symptoms.chief_complaint.lower() for symptom in critical_symptoms):
            score = 1

        # Level 2: High-risk conditions requiring immediate evaluation
        elif symptoms.pain_scale >= 8 or symptoms.vital_signs.get("systolic_bp", 120) < 90:
            score = 2

        # Level 3: Urgent but stable conditions
        elif symptoms.pain_scale >= 6 or "chest_pain" in symptoms.chief_complaint.lower():
            score = 3

        # Level 4: Less urgent conditions
        elif symptoms.pain_scale >= 4 or len(symptoms.associated_symptoms) > 2:
            score = 4

        # Level 5: Non-urgent conditions
        else:
            score = 5

        acuity = AcuityLevel(score)

        # Determine recommended actions and resources
        actions_and_resources = {
            AcuityLevel.LEVEL_1: ("Immediate resuscitation", "5 minutes", ["emergency_team", "icu_bed", "code_team"]),
            AcuityLevel.LEVEL_2: ("Immediate evaluation", "10 minutes", ["emergency_physician", "monitoring", "labs"]),
            AcuityLevel.LEVEL_3: ("Urgent evaluation", "30 minutes", ["urgent_care", "diagnostic_imaging"]),
            AcuityLevel.LEVEL_4: ("Prompt evaluation", "1 hour", ["primary_care", "basic_labs"]),
            AcuityLevel.LEVEL_5: ("Routine evaluation", "2-4 hours", ["triage_nurse", "registration"])
        }

        action, wait_time, resources = actions_and_resources[acuity]

        return TriageResult(acuity, action, wait_time, resources)

class OmniCoord:
    """Care Coordination Engine"""

    def __init__(self, fhir_connector: FHIRConnector, agent_link: AgentLink):
        self.fhir = fhir_connector
        self.agent_link = agent_link

    def create_care_plan(self, patient_id: str, triage_result: TriageResult) -> Dict[str, Any]:
        """Create FHIR CarePlan based on triage assessment"""

        care_plan = {
            "resourceType": "CarePlan",
            "status": "active",
            "intent": "plan",
            "subject": {"reference": f"Patient/{patient_id}"},
            "period": {"start": datetime.now().isoformat()},
            "activity": []
        }

        # Add activities based on required resources
        for resource in triage_result.required_resources:
            activity = {
                "detail": {
                    "code": {
                        "coding": [{
                            "system": "http://snomed.info/sct",
                            "code": "385658003",
                            "display": resource.replace("_", " ").title()
                        }]
                    },
                    "status": "scheduled"
                }
            }
            care_plan["activity"].append(activity)

        # Create in FHIR
        result = self.fhir.create_care_plan(care_plan)
        if result:
            print(f"📋 Created CarePlan for patient {patient_id}")

        return result or care_plan

    def coordinate_handoff(self, patient_id: str, current_provider: str, next_provider: str) -> Dict[str, Any]:
        """Coordinate care handoff"""

        # Create FHIR Task for handoff
        task = {
            "resourceType": "Task",
            "status": "requested",
            "intent": "order",
            "priority": "urgent",
            "for": {"reference": f"Patient/{patient_id}"},
            "owner": {"reference": f"Practitioner/{next_provider}"},
            "description": f"Care handoff from {current_provider} to {next_provider}"
        }

        # Send A2A message
        handoff_result = self.agent_link.coordinate_care_handoff(patient_id, current_provider, next_provider)

        # Create FHIR task
        task_result = self.fhir.create_task(task)

        return {
            "handoff_message": handoff_result,
            "fhir_task": task_result,
            "status": "coordinated"
        }

class FHIRSense:
    """FHIR Integration Specialist"""

    def __init__(self, connector: FHIRConnector):
        self.connector = connector

    def create_triage_encounter(self, patient_id: str, triage_result: TriageResult) -> Dict[str, Any]:
        """Create FHIR Encounter for triage"""

        encounter = {
            "resourceType": "Encounter",
            "status": "in-progress",
            "class": {
                "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                "code": "EMER"
            },
            "subject": {"reference": f"Patient/{patient_id}"},
            "period": {"start": datetime.now().isoformat()},
            "extension": [{
                "url": "http://sharp.org/extensions/triage-score",
                "valueInteger": triage_result.acuity_level.value
            }, {
                "url": "http://sharp.org/extensions/recommended-action",
                "valueString": triage_result.recommended_action
            }]
        }

        return self.connector.create_encounter(encounter)

class AlertPulse:
    """Real-time Monitoring & Alerts"""

    def __init__(self):
        self.active_alerts = []

    def monitor_patient(self, patient_id: str, vital_signs: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Monitor patient vitals and generate alerts"""

        alerts = []

        # Critical thresholds
        if vital_signs.get("heart_rate", 70) > 120:
            alerts.append({
                "type": "critical",
                "message": f"Tachycardia detected for patient {patient_id}",
                "action_required": "immediate assessment"
            })

        if vital_signs.get("systolic_bp", 120) < 90:
            alerts.append({
                "type": "critical",
                "message": f"Hypotension detected for patient {patient_id}",
                "action_required": "fluid resuscitation protocol"
            })

        if vital_signs.get("oxygen_sat", 98) < 92:
            alerts.append({
                "type": "urgent",
                "message": f"Hypoxemia detected for patient {patient_id}",
                "action_required": "oxygen supplementation"
            })

        self.active_alerts.extend(alerts)
        return alerts

class NexusCare:
    """Main NEXUS CARE Agent"""

    def __init__(self, fhir_connector: Optional[FHIRConnector] = None, agent_link: Optional[AgentLink] = None):
        self.fhir_connector = fhir_connector or FHIRConnector()
        self.agent_link = agent_link or AgentLink()
        self.triage_engine = TriageX()
        self.coordinator = OmniCoord(self.fhir_connector, self.agent_link)
        self.fhir_sense = FHIRSense(self.fhir_connector)
        self.alert_monitor = AlertPulse()

        print("🦸‍♂️ NEXUS CARE activated - Healthcare Coordination Superhero ready!")

    def process_patient_arrival(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Main workflow for processing patient arrival"""

        patient_id = patient_data.get("patient_id", "unknown")
        symptoms = PatientSymptom(
            chief_complaint=patient_data.get("chief_complaint", ""),
            vital_signs=patient_data.get("vital_signs", {}),
            pain_scale=patient_data.get("pain_scale", 0),
            duration=patient_data.get("duration", ""),
            associated_symptoms=patient_data.get("associated_symptoms", [])
        )

        print(f"🚑 Processing patient {patient_id} - {symptoms.chief_complaint}")

        # Step 1: Triage assessment
        triage_result = self.triage_engine.assess_acuity(symptoms)
        print(f"🏥 Triage Result: Level {triage_result.acuity_level.value} - {triage_result.recommended_action}")

        # Step 2: Create FHIR Encounter
        encounter = self.fhir_sense.create_triage_encounter(patient_id, triage_result)
        if encounter:
            print(f"📄 Created FHIR Encounter: {encounter.get('id')}")

        # Step 3: Create Care Plan
        care_plan = self.coordinator.create_care_plan(patient_id, triage_result)

        # Step 4: Monitor for alerts
        alerts = self.alert_monitor.monitor_patient(patient_id, symptoms.vital_signs)
        if alerts:
            print(f"🚨 ALERTS: {len(alerts)} critical conditions detected")

        # Step 5: Coordinate initial handoff if needed
        if triage_result.acuity_level.value <= 3:
            handoff = self.coordinator.coordinate_handoff(
                patient_id,
                "triage_nurse",
                "emergency_physician" if triage_result.acuity_level.value <= 2 else "urgent_care_provider"
            )
            print(f"🤝 Coordinated handoff: {handoff.get('status')}")

        return {
            "patient_id": patient_id,
            "triage_result": {
                "level": triage_result.acuity_level.value,
                "action": triage_result.recommended_action,
                "wait_time": triage_result.estimated_wait_time
            },
            "fhir_resources": {
                "encounter_id": encounter.get("id") if encounter else None,
                "care_plan_id": care_plan.get("id") if care_plan else None
            },
            "alerts": alerts,
            "coordination_status": "completed"
        }

    def coordinate_care_workflow(self, workflow_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle care coordination requests"""

        action = workflow_data.get("action", "")
        patient_id = workflow_data.get("patient_id", "")

        if action == "handoff":
            result = self.coordinator.coordinate_handoff(
                patient_id,
                workflow_data.get("from_provider", ""),
                workflow_data.get("to_provider", "")
            )
            return {"workflow": "handoff", "result": result}

        elif action == "specialist_consult":
            # Coordinate with specialist agent
            consult_request = {
                "action": "consultation_request",
                "patient_id": patient_id,
                "specialty": workflow_data.get("specialty", ""),
                "urgency": workflow_data.get("urgency", "routine")
            }
            result = self.agent_link.send_message("specialist", consult_request)
            return {"workflow": "specialist_consult", "result": result}

        return {"error": "Unknown workflow action"}

def demo_workflow():
    """Demonstrate NEXUS CARE capabilities"""

    agent = NexusCare()

    # Sample patient arrival
    patient_data = {
        "patient_id": "P001",
        "chief_complaint": "Severe chest pain",
        "vital_signs": {
            "heart_rate": 110,
            "systolic_bp": 140,
            "diastolic_bp": 90,
            "oxygen_sat": 96,
            "temperature": 98.6
        },
        "pain_scale": 8,
        "duration": "30 minutes",
        "associated_symptoms": ["shortness_of_breath", "nausea"]
    }

    result = agent.process_patient_arrival(patient_data)
    print("\n📊 WORKFLOW RESULT:")
    print(json.dumps(result, indent=2))

    # Sample care coordination
    coord_data = {
        "action": "specialist_consult",
        "patient_id": "P001",
        "specialty": "cardiology",
        "urgency": "urgent"
    }

    coord_result = agent.coordinate_care_workflow(coord_data)
    print("\n🤝 COORDINATION RESULT:")
    print(json.dumps(coord_result, indent=2))

if __name__ == "__main__":
    demo_workflow()