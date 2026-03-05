#!/usr/bin/env python3
"""
Quick demo script to show the pipeline in action

This script demonstrates the Clara Answers automation pipeline
by processing a demo transcript and generating v1 configuration.
"""

from pipeline import ClaraPipeline
from pathlib import Path

def run_demo():
    """Run a quick demonstration of the pipeline"""
    pipeline = ClaraPipeline()
    
    print("=" * 60)
    print("Clara Answers - Pipeline Demo")
    print("=" * 60)
    
    # Load demo transcript
    demo_transcript = Path("test_transcripts/ABC_demo_call.txt").read_text()
    
    print("\n📄 Processing demo transcript...")
    result = pipeline.process_demo_transcript(
        transcript=demo_transcript,
        account_id="DEMO_001",
        company_name="Demo Fire Protection"
    )
    
    print(f"✅ Success! Created v1 for account: {result['account_id']}")
    print(f"📁 Output directory: {result['output_dir']}")
    print(f"📊 Files created: {len(result['files_created'])}")
    
    for file in result['files_created']:
        print(f"   - {file}")
    
    print("\n" + "=" * 60)
    print("Demo complete! Check the outputs/ directory.")
    print("=" * 60)

if __name__ == "__main__":
    run_demo()
