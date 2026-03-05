"""
Pipeline Orchestrator

Main processing pipeline that coordinates extraction, generation, patching, and diffing.
Handles the complete workflow from transcript to AI agent configuration.

Key Features:
- Idempotent operations (safe to re-run)
- Version control (v1 for demo, v2 for onboarding)
- Change tracking and diff generation
- Comprehensive logging

Author: Clara Answers Team
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import logging
from datetime import datetime

from scripts.extractor import TranscriptExtractor
from scripts.agent_generator import AgentGenerator
from scripts.patcher import AccountPatcher, AgentSpecPatcher
from scripts.diff_generator import DiffGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ClaraPipeline:
    """Main automation pipeline for Clara onboarding"""
    
    def __init__(self, output_base_dir: str = "outputs/accounts"):
        self.output_base_dir = Path(output_base_dir)
        self.output_base_dir.mkdir(parents=True, exist_ok=True)
        
        self.extractor = TranscriptExtractor()
        self.agent_generator = AgentGenerator()
        self.patcher = AccountPatcher()
        self.spec_patcher = AgentSpecPatcher()
        self.diff_generator = DiffGenerator()
    
    def process_demo_transcript(self, transcript_path: str, account_id: str, 
                                company_name: str) -> Dict[str, Any]:
        """
        Process a demo call transcript to generate v1 configuration
        
        Args:
            transcript_path: Path to transcript file
            account_id: Unique account ID
            company_name: Company name
        
        Returns:
            Status dict with paths to generated files
        """
        logger.info(f"Processing demo transcript for {company_name} ({account_id})")
        
        # Read transcript
        with open(transcript_path, 'r', encoding='utf-8') as f:
            transcript = f.read()
        
        # Extract account memo
        memo = self.extractor.extract_account_memo(transcript, account_id, company_name, "demo")
        
        # Generate agent spec
        agent_spec = self.agent_generator.generate_agent_spec(memo, "v1")
        
        # Save v1 files
        account_dir = self.output_base_dir / account_id / "v1"
        account_dir.mkdir(parents=True, exist_ok=True)
        
        memo_path = account_dir / "account_memo.json"
        spec_path = account_dir / "agent_spec.json"
        transcript_copy = account_dir / "transcript.txt"
        
        with open(memo_path, 'w', encoding='utf-8') as f:
            json.dump(memo, f, indent=2)
        
        with open(spec_path, 'w', encoding='utf-8') as f:
            json.dump(agent_spec, f, indent=2)
        
        with open(transcript_copy, 'w', encoding='utf-8') as f:
            f.write(transcript)
        
        logger.info(f"Generated v1 configuration for {company_name}")
        
        return {
            "status": "success",
            "version": "v1",
            "account_id": account_id,
            "company_name": company_name,
            "memo_path": str(memo_path),
            "agent_spec_path": str(spec_path),
            "unknowns_count": len(memo.get("questions_or_unknowns", []))
        }
    
    def process_onboarding_transcript(self, transcript_path: str, account_id: str) -> Dict[str, Any]:
        """
        Process onboarding transcript to update v1 to v2
        
        Args:
            transcript_path: Path to onboarding transcript
            account_id: Account ID (must have existing v1)
        
        Returns:
            Status dict with paths and diff info
        """
        logger.info(f"Processing onboarding transcript for account {account_id}")
        
        # Check if v1 exists
        v1_dir = self.output_base_dir / account_id / "v1"
        if not v1_dir.exists():
            return {
                "status": "error",
                "message": "v1 not found. Process demo transcript first."
            }
        
        # Load v1 memo
        v1_memo_path = v1_dir / "account_memo.json"
        with open(v1_memo_path, 'r', encoding='utf-8') as f:
            v1_memo = json.load(f)
        
        company_name = v1_memo.get("company_name", "")
        
        # Read onboarding transcript
        with open(transcript_path, 'r', encoding='utf-8') as f:
            transcript = f.read()
        
        # Extract new memo
        v2_memo_raw = self.extractor.extract_account_memo(
            transcript, account_id, company_name, "onboarding"
        )
        
        # Patch v1 with v2 data
        v2_memo = self.patcher.patch_account_memo(v1_memo, v2_memo_raw)
        
        # Generate v2 agent spec
        v2_agent_spec_raw = self.agent_generator.generate_agent_spec(v2_memo, "v2")
        
        # Load v1 agent spec for patching
        v1_spec_path = v1_dir / "agent_spec.json"
        with open(v1_spec_path, 'r', encoding='utf-8') as f:
            v1_agent_spec = json.load(f)
        
        v2_agent_spec = self.spec_patcher.patch_agent_spec(v1_agent_spec, v2_agent_spec_raw)
        
        # Generate diffs
        memo_diff = self.diff_generator.generate_memo_diff(v1_memo, v2_memo)
        agent_diff = self.diff_generator.generate_agent_spec_diff(v1_agent_spec, v2_agent_spec)
        
        # Save v2 files
        v2_dir = self.output_base_dir / account_id / "v2"
        v2_dir.mkdir(parents=True, exist_ok=True)
        
        v2_memo_path = v2_dir / "account_memo.json"
        v2_spec_path = v2_dir / "agent_spec.json"
        diff_path = v2_dir / "changes.json"
        agent_diff_path = v2_dir / "agent_spec_diff.json"
        transcript_copy = v2_dir / "transcript.txt"
        
        with open(v2_memo_path, 'w', encoding='utf-8') as f:
            json.dump(v2_memo, f, indent=2)
        
        with open(v2_spec_path, 'w', encoding='utf-8') as f:
            json.dump(v2_agent_spec, f, indent=2)
        
        with open(diff_path, 'w', encoding='utf-8') as f:
            json.dump(memo_diff, f, indent=2)
        
        with open(agent_diff_path, 'w', encoding='utf-8') as f:
            json.dump(agent_diff, f, indent=2)
        
        with open(transcript_copy, 'w', encoding='utf-8') as f:
            f.write(transcript)
        
        # Generate HTML diff report
        html_report = self.diff_generator.generate_html_diff_report(memo_diff)
        html_path = v2_dir / "changes_report.html"
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html_report)
        
        logger.info(f"Generated v2 configuration for {company_name}")
        logger.info(f"Changes: {len(memo_diff.get('changed_fields', []))} fields updated")
        
        return {
            "status": "success",
            "version": "v2",
            "account_id": account_id,
            "company_name": company_name,
            "memo_path": str(v2_memo_path),
            "agent_spec_path": str(v2_spec_path),
            "diff_path": str(diff_path),
            "html_report_path": str(html_path),
            "changes_count": len(memo_diff.get("changed_fields", [])),
            "unknowns_count": len(v2_memo.get("questions_or_unknowns", []))
        }
    
    def get_account_info(self, account_id: str) -> Optional[Dict[str, Any]]:
        """
        Get information about an account
        
        Args:
            account_id: Account ID
        
        Returns:
            Account info dict or None
        """
        account_dir = self.output_base_dir / account_id
        if not account_dir.exists():
            return None
        
        info = {
            "account_id": account_id,
            "versions": []
        }
        
        # Check for v1
        v1_dir = account_dir / "v1"
        if v1_dir.exists():
            v1_memo_path = v1_dir / "account_memo.json"
            if v1_memo_path.exists():
                with open(v1_memo_path, 'r', encoding='utf-8') as f:
                    v1_memo = json.load(f)
                info["company_name"] = v1_memo.get("company_name", "")
                info["versions"].append({
                    "version": "v1",
                    "type": "demo",
                    "extracted_at": v1_memo.get("extracted_at", ""),
                    "unknowns_count": len(v1_memo.get("questions_or_unknowns", []))
                })
        
        # Check for v2
        v2_dir = account_dir / "v2"
        if v2_dir.exists():
            v2_memo_path = v2_dir / "account_memo.json"
            if v2_memo_path.exists():
                with open(v2_memo_path, 'r', encoding='utf-8') as f:
                    v2_memo = json.load(f)
                
                changes_path = v2_dir / "changes.json"
                changes_count = 0
                if changes_path.exists():
                    with open(changes_path, 'r', encoding='utf-8') as f:
                        changes = json.load(f)
                    changes_count = len(changes.get("changed_fields", []))
                
                info["versions"].append({
                    "version": "v2",
                    "type": "onboarding",
                    "extracted_at": v2_memo.get("extracted_at", ""),
                    "unknowns_count": len(v2_memo.get("questions_or_unknowns", [])),
                    "changes_count": changes_count
                })
        
        return info if info["versions"] else None
    
    def list_all_accounts(self) -> list:
        """List all processed accounts"""
        accounts = []
        
        if not self.output_base_dir.exists():
            return accounts
        
        for account_dir in self.output_base_dir.iterdir():
            if account_dir.is_dir():
                account_info = self.get_account_info(account_dir.name)
                if account_info:
                    accounts.append(account_info)
        
        return sorted(accounts, key=lambda x: x.get("company_name", ""))


if __name__ == "__main__":
    # Example usage
    pipeline = ClaraPipeline()
    
    print("Clara Pipeline initialized")
    print(f"Output directory: {pipeline.output_base_dir}")
