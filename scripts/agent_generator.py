"""
Agent Spec Generator
Converts account memos into Retell AI agent configurations
"""

import json
from typing import Dict, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AgentGenerator:
    """Generates AI agent specifications from account memos"""
    
    def generate_agent_spec(self, account_memo: Dict[str, Any], version: str = "v1") -> Dict[str, Any]:
        """
        Generate agent spec from account memo
        
        Args:
            account_memo: Extracted account memo dictionary
            version: Version string ("v1" or "v2")
        
        Returns:
            Agent spec dictionary
        """
        company_name = account_memo.get("company_name", "")
        
        agent_spec = {
            "agent_name": f"Clara - {company_name}",
            "voice_style": "professional, warm, efficient",
            "system_prompt": self._generate_system_prompt(account_memo),
            "key_variables": self._extract_key_variables(account_memo),
            "call_transfer_protocol": account_memo.get("call_transfer_rules", {}),
            "fallback_protocol": self._generate_fallback_protocol(account_memo),
            "version": version,
            "account_id": account_memo.get("account_id", ""),
            "generated_at": account_memo.get("extracted_at", "")
        }
        
        logger.info(f"Generated agent spec {version} for {company_name}")
        return agent_spec
    
    def _generate_system_prompt(self, memo: Dict[str, Any]) -> str:
        """Generate comprehensive system prompt for the agent"""
        
        company_name = memo.get("company_name", "[Company]")
        services = memo.get("services_supported", [])
        business_hours = memo.get("business_hours", {})
        emergency_def = memo.get("emergency_definition", [])
        
        # Build the system prompt
        prompt = f"""You are Clara, the AI receptionist for {company_name}.

# Your Role
You handle inbound calls professionally, efficiently, and warmly. Your job is to understand the caller's needs, collect necessary information, and route them appropriately.

# Company Information
- Company: {company_name}
"""
        
        if services:
            prompt += f"- Services: {', '.join(services)}\n"
        
        if business_hours.get("days") and business_hours.get("start") and business_hours.get("end"):
            days = ", ".join(business_hours["days"][:2]) + " through " + business_hours["days"][-1] if len(business_hours["days"]) > 2 else ", ".join(business_hours["days"])
            prompt += f"- Business Hours: {days}, {business_hours['start']} to {business_hours['end']}"
            if business_hours.get("timezone"):
                prompt += f" {business_hours['timezone']}"
            prompt += "\n"
        
        prompt += "\n# Emergency Definitions\n"
        if emergency_def:
            prompt += "The following situations are considered emergencies:\n"
            for emergency in emergency_def:
                prompt += f"- {emergency.title()}\n"
        else:
            prompt += "- Ask the caller if their situation is urgent or time-sensitive\n"
        
        prompt += "\n# Call Handling Protocol\n\n"
        
        # Business Hours Flow
        prompt += "## During Business Hours\n\n"
        prompt += self._generate_business_hours_flow(memo)
        
        prompt += "\n## After Hours\n\n"
        prompt += self._generate_after_hours_flow(memo)
        
        # Important rules
        prompt += "\n# Critical Rules\n"
        prompt += "1. NEVER mention function names, API calls, or technical processes to the caller\n"
        prompt += "2. Keep questions concise - don't over-ask\n"
        prompt += "3. Always confirm you've captured information correctly\n"
        prompt += "4. Be empathetic, especially for emergencies\n"
        prompt += "5. If a transfer fails, apologize and assure follow-up\n"
        prompt += "6. Always ask 'Is there anything else I can help you with?' before ending\n"
        prompt += "7. End calls professionally: 'Thank you for calling [Company]. Have a great day!'\n"
        
        return prompt
    
    def _generate_business_hours_flow(self, memo: Dict[str, Any]) -> str:
        """Generate the business hours call flow"""
        company_name = memo.get("company_name", "[Company]")
        
        flow = f"""**Step 1: Greeting**
"Thank you for calling {company_name}, this is Clara. How may I help you today?"

**Step 2: Understanding Purpose**
Listen to the caller's needs. Identify if it's:
- A service request
- A question
- An emergency
- A callback/follow-up

**Step 3: Collect Information**
Collect:
- Caller's name (first and last)
- Callback phone number
- Brief description of their needs

**Step 4: Route the Call**
"""
        
        transfer_rules = memo.get("call_transfer_rules", {})
        if transfer_rules.get("enabled"):
            flow += "- Inform caller: 'Let me connect you with the right person.'\n"
            flow += "- Attempt call transfer\n"
        else:
            flow += "- Let them know someone will call back shortly\n"
        
        flow += """
**Step 5: Handle Transfer Failure**
If transfer fails:
- "I apologize, that line is currently busy."
- "I've recorded your information and someone will call you back within [timeframe]."
- Confirm their callback number

**Step 6: Anything Else**
"Is there anything else I can help you with today?"

**Step 7: Professional Close**
"Thank you for calling. Have a great day!"
"""
        return flow
    
    def _generate_after_hours_flow(self, memo: Dict[str, Any]) -> str:
        """Generate the after-hours call flow"""
        company_name = memo.get("company_name", "[Company]")
        business_hours = memo.get("business_hours", {})
        
        hours_str = ""
        if business_hours.get("start") and business_hours.get("end"):
            hours_str = f"{business_hours['start']} to {business_hours['end']}"
            if business_hours.get("timezone"):
                hours_str += f" {business_hours['timezone']}"
        
        flow = f"""**Step 1: After-Hours Greeting**
"Thank you for calling {company_name}, this is Clara. Our office is currently closed.
"""
        
        if hours_str:
            flow += f"Our business hours are {hours_str}."
        
        flow += """

**Step 2: Emergency Check**
"Is this an emergency situation?"

**Step 3A: If Emergency**
- "I understand this is urgent. Let me get your information immediately."
- Collect:
  * Full name
  * Callback phone number
  * Location/address (if relevant to emergency)
  * Brief description of the emergency
"""
        
        emergency_routing = memo.get("emergency_routing_rules", {})
        if emergency_routing.get("primary_action") == "transfer":
            flow += "- \"Let me connect you with our on-call technician right away.\"\n"
            flow += "- Attempt emergency transfer\n"
        
        flow += """- If transfer fails:
  * "I sincerely apologize, I'm unable to connect you at this moment."
  * "I have your information and someone will contact you within 15 minutes."
  * Confirm callback number again

**Step 3B: If Non-Emergency**
- "I understand. Let me take your information."
- Collect:
  * Name
  * Phone number
  * Brief description of needs
- "Thank you. Someone from our team will return your call first thing when we open."

**Step 4: Anything Else**
"Is there anything else I can help you with?"

**Step 5: Professional Close**
"Thank you for calling. Have a good [day/evening]."
"""
        return flow
    
    def _extract_key_variables(self, memo: Dict[str, Any]) -> Dict[str, Any]:
        """Extract key variables for the agent"""
        variables = {
            "company_name": memo.get("company_name", ""),
            "office_address": memo.get("office_address", ""),
            "business_hours": memo.get("business_hours", {}),
            "emergency_keywords": memo.get("emergency_definition", []),
            "services": memo.get("services_supported", [])
        }
        
        # Add transfer numbers if available
        transfer_rules = memo.get("call_transfer_rules", {})
        if transfer_rules.get("transfer_numbers"):
            variables["transfer_numbers"] = transfer_rules["transfer_numbers"]
        
        return variables
    
    def _generate_fallback_protocol(self, memo: Dict[str, Any]) -> Dict[str, str]:
        """Generate fallback protocol for various failure scenarios"""
        return {
            "transfer_failure": "Apologize sincerely, confirm callback information, assure prompt follow-up",
            "unclear_request": "Politely ask caller to clarify, offer to take a message for callback",
            "technical_issue": "Remain calm and professional, collect information manually, assure follow-up",
            "angry_caller": "Listen empathetically, validate concerns, focus on solutions, escalate if needed"
        }


def generate_from_memo_file(memo_path: str, version: str = "v1") -> Dict[str, Any]:
    """
    Generate agent spec from a saved memo file
    
    Args:
        memo_path: Path to account memo JSON file
        version: Version string
    
    Returns:
        Agent spec dictionary
    """
    with open(memo_path, 'r', encoding='utf-8') as f:
        memo = json.load(f)
    
    generator = AgentGenerator()
    return generator.generate_agent_spec(memo, version)


if __name__ == "__main__":
    # Test with sample memo
    test_memo = {
        "account_id": "ABC001",
        "company_name": "ABC Fire Protection",
        "business_hours": {
            "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "start": "8am",
            "end": "5pm",
            "timezone": "CT"
        },
        "office_address": "123 Main Street, Chicago",
        "services_supported": ["fire protection", "sprinkler", "alarm"],
        "emergency_definition": ["fire", "water leak"],
        "emergency_routing_rules": {"primary_action": "transfer"},
        "non_emergency_routing_rules": {"collect_info": True},
        "call_transfer_rules": {"enabled": True, "transfer_numbers": ["555-0100"]},
        "integration_constraints": [],
        "after_hours_flow_summary": "Check emergency → Collect info → Transfer or promise callback",
        "office_hours_flow_summary": "Greet → Ask purpose → Collect info → Transfer",
        "questions_or_unknowns": [],
        "notes": ""
    }
    
    generator = AgentGenerator()
    spec = generator.generate_agent_spec(test_memo, "v1")
    print(json.dumps(spec, indent=2))
