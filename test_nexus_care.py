#!/usr/bin/env python3
"""
NEXUS CARE - Test Suite
Validates agent functionality without external dependencies
"""

import json
from nexus_care_agent import NexusCare, PatientSymptom, AcuityLevel

def test_triage_engine():
    """Test TriageX functionality"""
    print("🧪 Testing TriageX Engine...")

    from nexus_care_agent import TriageX
    engine = TriageX()

    # Test critical case
    critical_symptoms = PatientSymptom(
        chief_complaint="Cardiac arrest",
        vital_signs={"heart_rate": 0},
        pain_scale=0,
        duration="immediate",
        associated_symptoms=[]
    )

    result = engine.assess_acuity(critical_symptoms)
    assert result.acuity_level == AcuityLevel.LEVEL_1
    assert "resuscitation" in result.recommended_action.lower()
    print("✅ Critical triage test passed")

    # Test routine case
    routine_symptoms = PatientSymptom(
        chief_complaint="Slight headache",
        vital_signs={"heart_rate": 70, "systolic_bp": 120},
        pain_scale=2,
        duration="2 hours",
        associated_symptoms=[]
    )

    result = engine.assess_acuity(routine_symptoms)
    assert result.acuity_level == AcuityLevel.LEVEL_5
    assert "routine" in result.recommended_action.lower()
    print("✅ Routine triage test passed")

def test_agent_link():
    """Test AgentLink A2A functionality"""
    print("🧪 Testing AgentLink A2A Hub...")

    from nexus_care_agent import AgentLink
    hub = AgentLink()

    # Test message sending
    result = hub.send_message("lab", {"action": "blood_test", "patient_id": "P001"})
    assert result["status"] == "sent"
    assert result["target"] == "lab"
    print("✅ A2A message test passed")

    # Test care handoff
    handoff = hub.coordinate_care_handoff("P001", "nurse", "doctor")
    assert handoff["status"] == "coordinated"
    print("✅ Care handoff test passed")

def test_alert_pulse():
    """Test AlertPulse monitoring"""
    print("🧪 Testing AlertPulse Monitoring...")

    from nexus_care_agent import AlertPulse
    monitor = AlertPulse()

    # Test critical vitals
    alerts = monitor.monitor_patient("P001", {
        "heart_rate": 130,  # Tachycardia
        "systolic_bp": 80,   # Hypotension
        "oxygen_sat": 85    # Hypoxemia
    })

    assert len(alerts) == 3
    assert any("tachycardia" in alert["message"].lower() for alert in alerts)
    assert any("hypotension" in alert["message"].lower() for alert in alerts)
    assert any("hypoxemia" in alert["message"].lower() for alert in alerts)
    print("✅ Alert monitoring test passed")

def test_full_workflow():
    """Test complete patient workflow (mocked)"""
    print("🧪 Testing Full Workflow...")

    # Mock FHIR connector for testing
    class MockFHIRConnector:
        def create_encounter(self, data):
            return {"id": "enc_001", "resourceType": "Encounter"}
        def create_care_plan(self, data):
            return {"id": "cp_001", "resourceType": "CarePlan"}
        def create_task(self, data):
            return {"id": "task_001", "resourceType": "Task"}

    # Create agent with mock connector
    agent = NexusCare()
    agent.fhir_connector = MockFHIRConnector()

    # Test patient processing
    patient_data = {
        "patient_id": "TEST_001",
        "chief_complaint": "Chest pain",
        "vital_signs": {"heart_rate": 100, "systolic_bp": 95},
        "pain_scale": 7,
        "duration": "45 minutes",
        "associated_symptoms": ["sweating", "nausea"]
    }

    result = agent.process_patient_arrival(patient_data)

    # Validate results
    assert result["patient_id"] == "TEST_001"
    assert result["triage_result"]["level"] == 2  # Should be Level 2 due to hypotension
    assert result["fhir_resources"]["encounter_id"] == "enc_001"
    assert result["fhir_resources"]["care_plan_id"] == "cp_001"
    assert result["coordination_status"] == "completed"

    print("✅ Full workflow test passed")

def run_all_tests():
    """Run complete test suite"""
    print("🚀 Starting NEXUS CARE Test Suite\n")

    try:
        test_triage_engine()
        test_agent_link()
        test_alert_pulse()
        test_full_workflow()

        print("\n🎉 All tests passed! NEXUS CARE is ready for deployment.")
        return True

    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
