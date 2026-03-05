"""
Patcher Module
Updates v1 configurations to v2 based on onboarding transcripts
Preserves unchanged fields and creates clean diffs
"""

import json
from typing import Dict, Any, List, Tuple
from copy import deepcopy
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AccountPatcher:
    """Handles safe updates from v1 to v2"""
    
    def patch_account_memo(self, v1_memo: Dict[str, Any], v2_memo: Dict[str, Any]) -> Dict[str, Any]:
        """
        Patch v1 memo with v2 data, only updating fields that have meaningful changes
        
        Args:
            v1_memo: Original v1 account memo
            v2_memo: New data from onboarding transcript
        
        Returns:
            Updated memo (v2)
        """
        patched = deepcopy(v1_memo)
        
        # Always update metadata
        patched["extracted_at"] = v2_memo.get("extracted_at", "")
        patched["transcript_type"] = "onboarding"
        
        # Update fields that have new/better data
        update_rules = {
            "business_hours": self._should_update_business_hours,
            "office_address": self._should_update_simple_field,
            "services_supported": self._should_update_list,
            "emergency_definition": self._should_update_list,
            "emergency_routing_rules": self._should_update_dict,
            "non_emergency_routing_rules": self._should_update_dict,
            "call_transfer_rules": self._should_update_dict,
            "integration_constraints": self._should_update_list,
            "after_hours_flow_summary": self._should_update_simple_field,
            "office_hours_flow_summary": self._should_update_simple_field,
            "notes": self._should_update_notes
        }
        
        for field, should_update_func in update_rules.items():
            v1_value = v1_memo.get(field)
            v2_value = v2_memo.get(field)
            
            if should_update_func(v1_value, v2_value):
                patched[field] = v2_value
                logger.info(f"Updated field: {field}")
        
        # Merge questions/unknowns, removing resolved ones
        patched["questions_or_unknowns"] = self._merge_unknowns(
            v1_memo.get("questions_or_unknowns", []),
            v2_memo.get("questions_or_unknowns", [])
        )
        
        return patched
    
    def _should_update_business_hours(self, v1_value: Any, v2_value: Any) -> bool:
        """Check if business hours should be updated"""
        if not isinstance(v1_value, dict) or not isinstance(v2_value, dict):
            return bool(v2_value)
        
        # Update if v2 has more complete information
        v2_completeness = sum([
            bool(v2_value.get("days")),
            bool(v2_value.get("start")),
            bool(v2_value.get("end")),
            bool(v2_value.get("timezone"))
        ])
        
        v1_completeness = sum([
            bool(v1_value.get("days")),
            bool(v1_value.get("start")),
            bool(v1_value.get("end")),
            bool(v1_value.get("timezone"))
        ])
        
        return v2_completeness > v1_completeness
    
    def _should_update_simple_field(self, v1_value: Any, v2_value: Any) -> bool:
        """Update simple fields if v2 has data and v1 doesn't, or if different"""
        if not v1_value and v2_value:
            return True
        if v2_value and v2_value != v1_value:
            return True
        return False
    
    def _should_update_list(self, v1_value: Any, v2_value: Any) -> bool:
        """Update lists if v2 has more items or different items"""
        if not isinstance(v1_value, list):
            v1_value = []
        if not isinstance(v2_value, list):
            return False
        
        # Update if v2 has items and v1 doesn't
        if not v1_value and v2_value:
            return True
        
        # Update if v2 has more items
        if len(v2_value) > len(v1_value):
            return True
        
        # Update if items are different
        if set(v2_value) != set(v1_value):
            return True
        
        return False
    
    def _should_update_dict(self, v1_value: Any, v2_value: Any) -> bool:
        """Update dicts if v2 has more or different keys"""
        if not isinstance(v1_value, dict):
            v1_value = {}
        if not isinstance(v2_value, dict):
            return False
        
        # Update if v2 has meaningful data and v1 doesn't
        if not v1_value and v2_value:
            return True
        
        # Update if v2 has more keys
        if len(v2_value) > len(v1_value):
            return True
        
        # Update if any values are different
        for key in v2_value:
            if key in v1_value and v1_value[key] != v2_value[key]:
                return True
            if key not in v1_value and v2_value[key]:
                return True
        
        return False
    
    def _should_update_notes(self, v1_value: Any, v2_value: Any) -> bool:
        """Append notes rather than replace"""
        # This will be handled separately in merge_notes
        return False
    
    def _merge_unknowns(self, v1_unknowns: List[str], v2_unknowns: List[str]) -> List[str]:
        """
        Merge unknowns lists intelligently
        Remove items from v1 that are likely resolved in v2
        """
        # If v2 has no unknowns, assume everything was clarified
        if not v2_unknowns:
            return []
        
        # Otherwise return v2 unknowns (they represent current state)
        return v2_unknowns
    
    def merge_notes(self, v1_memo: Dict[str, Any], v2_memo: Dict[str, Any]) -> str:
        """Merge notes from v1 and v2"""
        v1_notes = v1_memo.get("notes", "").strip()
        v2_notes = v2_memo.get("notes", "").strip()
        
        if not v1_notes:
            return v2_notes
        if not v2_notes:
            return v1_notes
        
        # Combine both
        return f"{v1_notes}\n\n[From onboarding call]: {v2_notes}"


class AgentSpecPatcher:
    """Handles safe updates to agent specs"""
    
    def patch_agent_spec(self, v1_spec: Dict[str, Any], v2_spec: Dict[str, Any]) -> Dict[str, Any]:
        """
        Patch v1 agent spec to v2
        
        Args:
            v1_spec: Original agent spec
            v2_spec: New agent spec from v2 memo
        
        Returns:
            Patched v2 agent spec
        """
        # For agent specs, we mostly regenerate since they're derived
        # But we preserve any manual customizations if they exist
        
        patched = deepcopy(v2_spec)
        patched["version"] = "v2"
        
        # Check if v1 had manual customizations
        if "manual_customizations" in v1_spec:
            patched["manual_customizations"] = v1_spec["manual_customizations"]
        
        logger.info(f"Patched agent spec to v2 for {patched.get('agent_name', '')}")
        return patched


def patch_from_files(v1_memo_path: str, v2_memo_path: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Convenience function to patch from files
    
    Args:
        v1_memo_path: Path to v1 memo JSON
        v2_memo_path: Path to v2 memo JSON (newly extracted)
    
    Returns:
        Tuple of (patched_memo, original_v1_memo) for diff generation
    """
    with open(v1_memo_path, 'r', encoding='utf-8') as f:
        v1_memo = json.load(f)
    
    with open(v2_memo_path, 'r', encoding='utf-8') as f:
        v2_memo = json.load(f)
    
    patcher = AccountPatcher()
    patched = patcher.patch_account_memo(v1_memo, v2_memo)
    
    return patched, v1_memo


if __name__ == "__main__":
    # Test patching
    v1 = {
        "account_id": "ABC001",
        "company_name": "ABC Fire Protection",
        "business_hours": {
            "days": [],
            "start": "",
            "end": "",
            "timezone": ""
        },
        "office_address": "",
        "services_supported": ["fire protection"],
        "emergency_definition": [],
        "questions_or_unknowns": ["Business hours not specified", "Emergency definition not clear"],
        "notes": "Initial demo call"
    }
    
    v2 = {
        "account_id": "ABC001",
        "company_name": "ABC Fire Protection",
        "business_hours": {
            "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "start": "8am",
            "end": "5pm",
            "timezone": "CT"
        },
        "office_address": "123 Main St, Chicago, IL",
        "services_supported": ["fire protection", "sprinkler", "alarm"],
        "emergency_definition": ["fire", "water leak"],
        "questions_or_unknowns": [],
        "notes": "Confirmed all details in onboarding"
    }
    
    patcher = AccountPatcher()
    patched = patcher.patch_account_memo(v1, v2)
    print(json.dumps(patched, indent=2))
