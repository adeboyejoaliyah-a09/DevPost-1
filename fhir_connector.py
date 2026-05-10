#!/usr/bin/env python3
"""
NEXUS CARE - FHIR Sandbox Connection Script
Connects to HAPI FHIR R4 sandbox for testing healthcare coordination workflows.
"""

import requests
import json
from typing import Dict, Any, Optional

class FHIRConnector:
    """FHIR R4 connector for HAPI FHIR sandbox"""

    def __init__(self, base_url: str = "http://hapi.fhir.org/baseR4"):
        self.base_url = base_url
        self.session = requests.Session()

    def get_patient(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve patient resource by ID"""
        try:
            response = self.session.get(f"{self.base_url}/Patient/{patient_id}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error retrieving patient {patient_id}: {e}")
            return None

    def create_encounter(self, encounter_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new encounter resource"""
        try:
            headers = {'Content-Type': 'application/fhir+json'}
            response = self.session.post(
                f"{self.base_url}/Encounter",
                json=encounter_data,
                headers=headers
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error creating encounter: {e}")
            return None

    def create_care_plan(self, care_plan_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new care plan resource"""
        try:
            headers = {'Content-Type': 'application/fhir+json'}
            response = self.session.post(
                f"{self.base_url}/CarePlan",
                json=care_plan_data,
                headers=headers
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error creating care plan: {e}")
            return None

    def create_task(self, task_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new task resource"""
        try:
            headers = {'Content-Type': 'application/fhir+json'}
            response = self.session.post(
                f"{self.base_url}/Task",
                json=task_data,
                headers=headers
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error creating task: {e}")
            return None

    def search_patients(self, query_params: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """Search for patients with query parameters"""
        try:
            response = self.session.get(f"{self.base_url}/Patient", params=query_params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error searching patients: {e}")
            return None

def create_sample_triage_encounter() -> Dict[str, Any]:
    """Create sample encounter for triage testing"""
    return {
        "resourceType": "Encounter",
        "status": "in-progress",
        "class": {
            "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
            "code": "EMER"
        },
        "subject": {
            "reference": "Patient/example"
        },
        "period": {
            "start": "2024-01-15T10:00:00Z"
        },
        "reasonCode": [{
            "coding": [{
                "system": "http://snomed.info/sct",
                "code": "29857009",
                "display": "Chest pain"
            }]
        }],
        "extension": [{
            "url": "http://sharp.org/extensions/triage-score",
            "valueInteger": 2
        }]
    }

def main():
    """Test FHIR sandbox connection"""
    print("🔗 Connecting to HAPI FHIR R4 Sandbox...")
    connector = FHIRConnector()

    # Test connection by searching for patients
    print("\n🔍 Searching for example patients...")
    patients = connector.search_patients({"_count": "5"})
    if patients:
        print(f"Found {len(patients.get('entry', []))} patients")
        for entry in patients.get('entry', [])[:3]:
            patient = entry.get('resource', {})
            name = patient.get('name', [{}])[0]
            given = name.get('given', [])
            family = name.get('family', '')
            print(f"  - {given[0] if given else ''} {family}")

    # Create sample triage encounter
    print("\n🏥 Creating sample triage encounter...")
    encounter = create_sample_triage_encounter()
    result = connector.create_encounter(encounter)
    if result:
        print(f"✅ Created encounter with ID: {result.get('id')}")
    else:
        print("❌ Failed to create encounter")

if __name__ == "__main__":
    main()