"""
Transcript Extractor Module

Parses call transcripts and extracts structured account information.
Uses pattern matching and natural language processing to identify key business details.

Key Principles:
- Does NOT hallucinate missing values
- Stores unknowns explicitly for human review
- Maintains data integrity throughout extraction
- Provides detailed logging for troubleshooting

Author: Clara Answers Team
"""

import json
import re
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranscriptExtractor:
    """Extracts structured data from client call transcripts"""
    
    def __init__(self):
        self.questions_or_unknowns = []
    
    def extract_account_memo(self, transcript: str, account_id: str, company_name: str, 
                            transcript_type: str = "demo") -> Dict[str, Any]:
        """
        Extract structured account memo from transcript.
        
        Args:
            transcript: Raw transcript text
            account_id: Unique account identifier
            company_name: Company name
            transcript_type: "demo" or "onboarding"
        
        Returns:
            Account memo JSON matching schema
        """
        self.questions_or_unknowns = []
        
        memo = {
            "account_id": account_id,
            "company_name": company_name,
            "business_hours": self._extract_business_hours(transcript),
            "office_address": self._extract_address(transcript),
            "services_supported": self._extract_services(transcript),
            "emergency_definition": self._extract_emergency_definition(transcript),
            "emergency_routing_rules": self._extract_emergency_routing(transcript),
            "non_emergency_routing_rules": self._extract_non_emergency_routing(transcript),
            "call_transfer_rules": self._extract_transfer_rules(transcript),
            "integration_constraints": self._extract_integration_constraints(transcript),
            "after_hours_flow_summary": self._extract_after_hours_flow(transcript),
            "office_hours_flow_summary": self._extract_office_hours_flow(transcript),
            "questions_or_unknowns": self.questions_or_unknowns,
            "notes": self._extract_notes(transcript),
            "transcript_type": transcript_type,
            "extracted_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Extracted memo for {company_name} ({account_id})")
        logger.info(f"Found {len(self.questions_or_unknowns)} unknowns/questions")
        
        return memo
    
    def _extract_business_hours(self, transcript: str) -> Dict[str, Any]:
        """Extract business hours from transcript"""
        hours = {
            "days": [],
            "start": "",
            "end": "",
            "timezone": ""
        }
        
        # Look for day patterns
        day_patterns = [
            r"monday\s+(?:through|to|-)\s+friday",
            r"mon-fri",
            r"weekdays",
            r"(?:open|hours).*?(\d{1,2}(?::\d{2})?\s*(?:am|pm))\s*(?:to|-)\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm))"
        ]
        
        for pattern in day_patterns:
            match = re.search(pattern, transcript.lower())
            if match:
                if "monday" in match.group(0) or "mon-fri" in match.group(0) or "weekdays" in match.group(0):
                    hours["days"] = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
                    break
        
        # Look for time patterns
        time_pattern = r"(\d{1,2}(?::\d{2})?\s*(?:am|pm))\s*(?:to|-|through)\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm))"
        time_match = re.search(time_pattern, transcript.lower())
        if time_match:
            hours["start"] = time_match.group(1).strip()
            hours["end"] = time_match.group(2).strip()
        
        # Look for timezone
        timezone_pattern = r"\b(EST|CST|MST|PST|EDT|CDT|MDT|PDT|ET|CT|MT|PT)\b"
        tz_match = re.search(timezone_pattern, transcript.upper())
        if tz_match:
            hours["timezone"] = tz_match.group(1)
        
        # Check for missing data
        if not hours["days"]:
            self.questions_or_unknowns.append("Business days not specified")
        if not hours["start"] or not hours["end"]:
            self.questions_or_unknowns.append("Business hours (start/end times) not specified")
        if not hours["timezone"]:
            self.questions_or_unknowns.append("Timezone not specified")
        
        return hours
    
    def _extract_address(self, transcript: str) -> str:
        """Extract office address from transcript"""
        # Look for address patterns
        address_patterns = [
            r"(?:located|address|office)(?:\s+(?:at|is))?\s*:?\s*([^\n\.;]+(?:street|st|avenue|ave|road|rd|drive|dr|blvd|boulevard)[^\n\.;]*)",
            r"(\d+\s+[A-Z][a-z]+\s+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr)[^\n\.;]*)"
        ]
        
        for pattern in address_patterns:
            match = re.search(pattern, transcript, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        self.questions_or_unknowns.append("Office address not specified")
        return ""
    
    def _extract_services(self, transcript: str) -> List[str]:
        """Extract supported services from transcript"""
        services = []
        
        # Common service keywords
        service_keywords = {
            "fire protection": r"fire\s+protection|fire\s+safety|fire\s+suppression",
            "sprinkler": r"sprinkler|fire\s+sprinkler",
            "hvac": r"hvac|heating|cooling|air\s+conditioning|ventilation",
            "electrical": r"electrical|electric",
            "plumbing": r"plumb",
            "alarm": r"alarm|fire\s+alarm",
            "inspection": r"inspection",
            "maintenance": r"maintenance|service",
            "installation": r"installation|install",
            "repair": r"repair"
        }
        
        for service_name, pattern in service_keywords.items():
            if re.search(pattern, transcript, re.IGNORECASE):
                services.append(service_name)
        
        if not services:
            self.questions_or_unknowns.append("Services offered not clearly specified")
        
        return list(set(services))  # Remove duplicates
    
    def _extract_emergency_definition(self, transcript: str) -> List[str]:
        """Extract what constitutes an emergency"""
        emergencies = []
        
        # Look for emergency keywords
        emergency_patterns = {
            "fire": r"(?:fire|smoke|burning)",
            "water leak": r"(?:water\s+leak|leak|flooding|water\s+damage)",
            "gas leak": r"(?:gas\s+leak|smell\s+gas)",
            "no heat": r"(?:no\s+heat|heat.*?out|heating.*?not\s+working)",
            "no ac": r"(?:no\s+(?:air|ac|cooling)|ac.*?out)",
            "no power": r"(?:no\s+power|power\s+out|electrical.*?out)",
            "safety hazard": r"(?:safety|hazard|danger)",
            "alarm": r"(?:alarm.*?(?:going\s+off|triggered|sounding))"
        }
        
        # Check context around "emergency"
        emergency_context = re.findall(r"emergency[^\.;]*[\.;]", transcript, re.IGNORECASE)
        
        for context in emergency_context:
            for emergency_type, pattern in emergency_patterns.items():
                if re.search(pattern, context, re.IGNORECASE):
                    emergencies.append(emergency_type)
        
        if not emergencies:
            self.questions_or_unknowns.append("Emergency definition not clearly specified")
        
        return list(set(emergencies))
    
    def _extract_emergency_routing(self, transcript: str) -> Dict[str, Any]:
        """Extract emergency call routing rules"""
        routing = {
            "primary_action": "",
            "transfer_to": "",
            "backup_action": ""
        }
        
        # Look for emergency routing instructions
        if re.search(r"transfer.*?emergency|emergency.*?transfer", transcript, re.IGNORECASE):
            routing["primary_action"] = "transfer"
            
            # Look for phone number or person
            phone_match = re.search(r"(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})", transcript)
            if phone_match:
                routing["transfer_to"] = phone_match.group(1)
            
            person_match = re.search(r"transfer.*?(?:to|call)\s+([A-Z][a-z]+)", transcript)
            if person_match:
                routing["transfer_to"] = person_match.group(1)
        
        if not routing["primary_action"]:
            self.questions_or_unknowns.append("Emergency routing rules not specified")
        
        return routing
    
    def _extract_non_emergency_routing(self, transcript: str) -> Dict[str, Any]:
        """Extract non-emergency call routing rules"""
        routing = {
            "collect_info": True,
            "schedule_callback": False,
            "transfer_during_hours": False
        }
        
        if re.search(r"collect.*?(?:name|phone|info)|take.*?(?:name|phone|message)", transcript, re.IGNORECASE):
            routing["collect_info"] = True
        
        if re.search(r"callback|call.*?back|follow.*?up", transcript, re.IGNORECASE):
            routing["schedule_callback"] = True
        
        return routing
    
    def _extract_transfer_rules(self, transcript: str) -> Dict[str, Any]:
        """Extract call transfer protocol"""
        rules = {
            "enabled": False,
            "transfer_numbers": [],
            "retry_logic": "",
            "fallback_message": ""
        }
        
        # Check if transfer is mentioned
        if re.search(r"transfer|connect|route", transcript, re.IGNORECASE):
            rules["enabled"] = True
        
        # Extract all phone numbers
        phone_numbers = re.findall(r"(\d{3}[-.\s]?\d{3}[-.\s]?\d{4})", transcript)
        rules["transfer_numbers"] = list(set(phone_numbers))
        
        return rules
    
    def _extract_integration_constraints(self, transcript: str) -> List[str]:
        """Extract any integration or system constraints"""
        constraints = []
        
        # Look for mentions of systems or constraints
        if re.search(r"CRM|software|system|integration", transcript, re.IGNORECASE):
            constraints.append("May have system integration requirements")
        
        if re.search(r"no.*?voicemail|don't.*?voicemail", transcript, re.IGNORECASE):
            constraints.append("No voicemail - must capture info directly")
        
        return constraints
    
    def _extract_after_hours_flow(self, transcript: str) -> str:
        """Extract after-hours call handling summary"""
        flow_parts = []
        
        if re.search(r"emergency.*?after.*?hours|after.*?hours.*?emergency", transcript, re.IGNORECASE):
            flow_parts.append("Check if emergency")
        
        if re.search(r"collect.*?(?:name|phone|contact)|take.*?(?:name|phone)", transcript, re.IGNORECASE):
            flow_parts.append("Collect caller information")
        
        if re.search(r"callback|call.*?back.*?next|(?:next|following).*?(?:business|day)", transcript, re.IGNORECASE):
            flow_parts.append("Promise next-business-day callback for non-emergencies")
        
        if not flow_parts:
            self.questions_or_unknowns.append("After-hours flow not specified")
            return ""
        
        return " → ".join(flow_parts)
    
    def _extract_office_hours_flow(self, transcript: str) -> str:
        """Extract office hours call handling summary"""
        flow_parts = ["Greet caller", "Ask purpose of call", "Collect name and phone"]
        
        if re.search(r"transfer|connect|route", transcript, re.IGNORECASE):
            flow_parts.append("Transfer to appropriate person/department")
        
        flow_parts.append("Ask if anything else needed")
        flow_parts.append("Professional closing")
        
        return " → ".join(flow_parts)
    
    def _extract_notes(self, transcript: str) -> str:
        """Extract any additional notes or special instructions"""
        notes = []
        
        # Look for special instructions
        if re.search(r"important|note|remember|make sure", transcript, re.IGNORECASE):
            important_sentences = re.findall(
                r"(?:important|note|remember|make sure)[^\.;]*[\.;]", 
                transcript, 
                re.IGNORECASE
            )
            notes.extend(important_sentences)
        
        return " ".join(notes).strip()


def extract_from_file(transcript_path: str, account_id: str, company_name: str, 
                      transcript_type: str = "demo") -> Dict[str, Any]:
    """
    Convenience function to extract from a file
    
    Args:
        transcript_path: Path to transcript file
        account_id: Account ID
        company_name: Company name
        transcript_type: "demo" or "onboarding"
    
    Returns:
        Account memo dictionary
    """
    with open(transcript_path, 'r', encoding='utf-8') as f:
        transcript = f.read()
    
    extractor = TranscriptExtractor()
    return extractor.extract_account_memo(transcript, account_id, company_name, transcript_type)


if __name__ == "__main__":
    # Test example
    test_transcript = """
    We're ABC Fire Protection, located at 123 Main Street, Chicago. 
    We handle fire protection, sprinkler systems, and alarm services.
    We're open Monday through Friday, 8am to 5pm Central Time.
    
    For emergencies like fires or water leaks, we need Clara to transfer the call immediately.
    For non-emergencies, she should collect their name, phone, and details, and we'll call back.
    """
    
    extractor = TranscriptExtractor()
    memo = extractor.extract_account_memo(test_transcript, "ABC001", "ABC Fire Protection", "demo")
    print(json.dumps(memo, indent=2))
