"""
Diff Generator Module
Creates detailed changelogs between v1 and v2 configurations
"""

import json
from typing import Dict, Any, List
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DiffGenerator:
    """Generates detailed diffs between configuration versions"""
    
    def generate_memo_diff(self, v1_memo: Dict[str, Any], v2_memo: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive diff between v1 and v2 memos
        
        Args:
            v1_memo: Version 1 account memo
            v2_memo: Version 2 account memo
        
        Returns:
            Diff dictionary with changes
        """
        changes = {
            "account_id": v1_memo.get("account_id", ""),
            "company_name": v1_memo.get("company_name", ""),
            "diff_generated_at": datetime.utcnow().isoformat(),
            "from_version": "v1",
            "to_version": "v2",
            "changed_fields": [],
            "changes": {},
            "summary": ""
        }
        
        # Fields to compare
        fields_to_compare = [
            "business_hours",
            "office_address",
            "services_supported",
            "emergency_definition",
            "emergency_routing_rules",
            "non_emergency_routing_rules",
            "call_transfer_rules",
            "integration_constraints",
            "after_hours_flow_summary",
            "office_hours_flow_summary",
            "questions_or_unknowns",
            "notes"
        ]
        
        for field in fields_to_compare:
            v1_value = v1_memo.get(field)
            v2_value = v2_memo.get(field)
            
            if self._has_changed(v1_value, v2_value):
                changes["changed_fields"].append(field)
                changes["changes"][field] = {
                    "previous_value": v1_value,
                    "new_value": v2_value,
                    "change_type": self._determine_change_type(v1_value, v2_value),
                    "reason": self._generate_change_reason(field, v1_value, v2_value)
                }
        
        # Generate summary
        changes["summary"] = self._generate_summary(changes)
        
        logger.info(f"Generated diff: {len(changes['changed_fields'])} fields changed")
        return changes
    
    def _has_changed(self, v1_value: Any, v2_value: Any) -> bool:
        """Check if a value has meaningfully changed"""
        # Handle None and empty values
        if v1_value == v2_value:
            return False
        
        # Empty to filled is a change
        if not v1_value and v2_value:
            return True
        
        # Filled to different is a change
        if v1_value and v2_value and v1_value != v2_value:
            return True
        
        return False
    
    def _determine_change_type(self, v1_value: Any, v2_value: Any) -> str:
        """Determine the type of change"""
        if not v1_value and v2_value:
            return "added"
        elif v1_value and not v2_value:
            return "removed"
        elif isinstance(v1_value, dict) and isinstance(v2_value, dict):
            return "modified"
        elif isinstance(v1_value, list) and isinstance(v2_value, list):
            if len(v2_value) > len(v1_value):
                return "expanded"
            elif len(v2_value) < len(v1_value):
                return "reduced"
            else:
                return "modified"
        else:
            return "updated"
    
    def _generate_change_reason(self, field: str, v1_value: Any, v2_value: Any) -> str:
        """Generate human-readable reason for change"""
        change_type = self._determine_change_type(v1_value, v2_value)
        
        reasons = {
            "business_hours": f"Business hours {change_type} during onboarding call",
            "office_address": f"Office address {change_type}",
            "services_supported": f"Services list {change_type}",
            "emergency_definition": f"Emergency definitions {change_type}",
            "emergency_routing_rules": f"Emergency routing {change_type}",
            "non_emergency_routing_rules": f"Non-emergency routing {change_type}",
            "call_transfer_rules": f"Transfer rules {change_type}",
            "integration_constraints": f"Integration constraints {change_type}",
            "after_hours_flow_summary": f"After-hours flow {change_type}",
            "office_hours_flow_summary": f"Office hours flow {change_type}",
            "questions_or_unknowns": "Unknowns resolved or updated",
            "notes": "Additional notes added"
        }
        
        return reasons.get(field, f"Field {change_type}")
    
    def _generate_summary(self, changes: Dict[str, Any]) -> str:
        """Generate human-readable summary of changes"""
        num_changes = len(changes["changed_fields"])
        
        if num_changes == 0:
            return "No changes detected between v1 and v2"
        
        summary_parts = [f"Updated {num_changes} field(s) during onboarding:\n"]
        
        # Categorize changes
        additions = []
        modifications = []
        expansions = []
        
        for field, change_data in changes["changes"].items():
            change_type = change_data["change_type"]
            
            if change_type == "added":
                additions.append(field)
            elif change_type == "expanded":
                expansions.append(field)
            else:
                modifications.append(field)
        
        if additions:
            summary_parts.append(f"- Added: {', '.join(additions)}")
        if expansions:
            summary_parts.append(f"- Expanded: {', '.join(expansions)}")
        if modifications:
            summary_parts.append(f"- Modified: {', '.join(modifications)}")
        
        return "\n".join(summary_parts)
    
    def generate_agent_spec_diff(self, v1_spec: Dict[str, Any], v2_spec: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate diff for agent specs
        
        Args:
            v1_spec: Version 1 agent spec
            v2_spec: Version 2 agent spec
        
        Returns:
            Agent spec diff
        """
        changes = {
            "agent_name": v1_spec.get("agent_name", ""),
            "diff_generated_at": datetime.utcnow().isoformat(),
            "from_version": "v1",
            "to_version": "v2",
            "changed_fields": [],
            "changes": {},
            "prompt_changed": False
        }
        
        # Compare key fields
        fields = ["voice_style", "system_prompt", "key_variables", 
                 "call_transfer_protocol", "fallback_protocol"]
        
        for field in fields:
            v1_value = v1_spec.get(field)
            v2_value = v2_spec.get(field)
            
            if v1_value != v2_value:
                changes["changed_fields"].append(field)
                changes["changes"][field] = {
                    "changed": True,
                    "change_type": self._determine_change_type(v1_value, v2_value)
                }
                
                if field == "system_prompt":
                    changes["prompt_changed"] = True
                    # Don't include full prompts in diff - they're too long
                    changes["changes"][field]["note"] = "System prompt updated (see full spec for details)"
        
        return changes
    
    def generate_html_diff_report(self, memo_diff: Dict[str, Any]) -> str:
        """
        Generate HTML report of changes for easy viewing
        
        Args:
            memo_diff: Memo diff dictionary
        
        Returns:
            HTML string
        """
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Changes: {memo_diff.get('company_name', 'Account')} - v1 to v2</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; }}
        h1 {{ color: #333; }}
        .summary {{ background: #e3f2fd; padding: 15px; border-radius: 4px; margin: 20px 0; }}
        .change {{ margin: 20px 0; padding: 15px; border-left: 4px solid #2196F3; background: #f9f9f9; }}
        .change-header {{ font-weight: bold; color: #1976D2; margin-bottom: 10px; }}
        .change-type {{ display: inline-block; padding: 2px 8px; border-radius: 3px; font-size: 12px; margin-left: 10px; }}
        .added {{ background: #4CAF50; color: white; }}
        .modified {{ background: #FF9800; color: white; }}
        .expanded {{ background: #2196F3; color: white; }}
        .value {{ margin: 5px 0; padding: 10px; background: white; border-radius: 4px; }}
        .label {{ font-weight: bold; color: #666; }}
        pre {{ background: #f5f5f5; padding: 10px; border-radius: 4px; overflow-x: auto; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Configuration Changes</h1>
        <p><strong>Account:</strong> {memo_diff.get('company_name', 'N/A')} ({memo_diff.get('account_id', 'N/A')})</p>
        <p><strong>Generated:</strong> {memo_diff.get('diff_generated_at', 'N/A')}</p>
        
        <div class="summary">
            <h2>Summary</h2>
            <p>{memo_diff.get('summary', 'No summary available')}</p>
        </div>
"""
        
        if memo_diff.get('changes'):
            html += "<h2>Detailed Changes</h2>"
            
            for field, change_data in memo_diff['changes'].items():
                change_type = change_data.get('change_type', 'modified')
                html += f"""
        <div class="change">
            <div class="change-header">
                {field.replace('_', ' ').title()}
                <span class="change-type {change_type}">{change_type}</span>
            </div>
            <div class="value">
                <span class="label">Previous:</span>
                <pre>{json.dumps(change_data.get('previous_value'), indent=2)}</pre>
            </div>
            <div class="value">
                <span class="label">New:</span>
                <pre>{json.dumps(change_data.get('new_value'), indent=2)}</pre>
            </div>
            <p><em>{change_data.get('reason', '')}</em></p>
        </div>
"""
        
        html += """
    </div>
</body>
</html>
"""
        return html


def generate_diff_from_files(v1_memo_path: str, v2_memo_path: str, 
                            output_path: str = None) -> Dict[str, Any]:
    """
    Generate diff from memo files
    
    Args:
        v1_memo_path: Path to v1 memo JSON
        v2_memo_path: Path to v2 memo JSON
        output_path: Optional path to save diff JSON
    
    Returns:
        Diff dictionary
    """
    with open(v1_memo_path, 'r', encoding='utf-8') as f:
        v1_memo = json.load(f)
    
    with open(v2_memo_path, 'r', encoding='utf-8') as f:
        v2_memo = json.load(f)
    
    generator = DiffGenerator()
    diff = generator.generate_memo_diff(v1_memo, v2_memo)
    
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(diff, f, indent=2)
        logger.info(f"Diff saved to {output_path}")
    
    return diff


if __name__ == "__main__":
    # Test diff generation
    v1 = {
        "account_id": "ABC001",
        "company_name": "ABC Fire Protection",
        "business_hours": {"days": [], "start": "", "end": "", "timezone": ""},
        "services_supported": ["fire protection"],
        "emergency_definition": [],
        "questions_or_unknowns": ["Business hours not specified"]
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
        "services_supported": ["fire protection", "sprinkler", "alarm"],
        "emergency_definition": ["fire", "water leak"],
        "questions_or_unknowns": []
    }
    
    generator = DiffGenerator()
    diff = generator.generate_memo_diff(v1, v2)
    print(json.dumps(diff, indent=2))
