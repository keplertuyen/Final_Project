#!/usr/bin/env python3
"""
Syntheprise Framework Doctor & Quality Gate Validator for BeautyAI
Usage: python scripts/doctor.py --quality-gate
"""

import os
import sys
import glob
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

def check_file_exists(rel_path: str, description: str) -> bool:
    full_path = PROJECT_ROOT / rel_path
    if full_path.exists():
        print(f"  [PASS] {description}: {rel_path}")
        return True
    else:
        print(f"  [FAIL] {description} MISSING: {rel_path}")
        return False

def check_markdown_quotes() -> int:
    """Check that markdown files don't use single quotes in text outside code blocks."""
    errors = 0
    md_files = glob.glob(str(PROJECT_ROOT / "**" / "*.md"), recursive=True)
    # Ignore node_modules, .venv
    md_files = [f for f in md_files if ".venv" not in f and "node_modules" not in f and "scratch" not in f]
    
    print("\n--- Checking Markdown Single-Quote Invariant ---")
    for filepath in md_files:
        rel = os.path.relpath(filepath, PROJECT_ROOT)
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
        
        in_code_block = False
        file_errors = 0
        for i, line in enumerate(lines, 1):
            if line.strip().startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            
            # Remove inline code `...`
            clean_line = re.sub(r"`[^`]*`", "", line)
            
            # Check for single quotes
            if "'" in clean_line:
                # Ignore apostrophes in contraction or common patterns if needed, but per rule: flag single quotes
                file_errors += 1
                
        if file_errors > 0:
            print(f"  [FAIL] {rel}: Found {file_errors} lines with single-quotes outside code blocks")
            errors += file_errors
        else:
            print(f"  [PASS] {rel}")
            
    return errors

def run_quality_gate():
    print("=" * 60)
    print(" Syntheprise Framework Quality Gate — BeautyAI Doctor")
    print("=" * 60)

    all_pass = True

    print("\n--- 1. Checking Core Governance Documentation ---")
    core_docs = [
        ("AGENTS.md", "Agent Constitution"),
        ("requirements.md", "Requirements Specification"),
        ("core-principles.md", "Core Principles & Invariants"),
        ("docs/traceability.md", "Traceability Matrix"),
        ("docs/testing-strategy.md", "Testing Strategy"),
        ("docs/qa-governance.md", "QA Governance"),
        ("docs/architecture.md", "System Architecture"),
    ]
    for rel_path, desc in core_docs:
        if not check_file_exists(rel_path, desc):
            all_pass = False

    print("\n--- 2. Checking Clean Data Artifacts ---")
    data_files = [
        ("data/cleaned/products_cleaned.csv", "Clean Products Dataset"),
        ("data/cleaned/reviews_cleaned.csv", "Clean Reviews Dataset"),
    ]
    for rel_path, desc in data_files:
        if not check_file_exists(rel_path, desc):
            all_pass = False

    print("\n--- 3. Checking ML Model Artifacts ---")
    model_files = [
        ("models/saved/collaborative.pkl", "Collaborative SVD Model"),
        ("models/saved/content_based.pkl", "Content-Based TF-IDF Model"),
    ]
    for rel_path, desc in model_files:
        if not check_file_exists(rel_path, desc):
            all_pass = False

    quote_errors = check_markdown_quotes()
    if quote_errors > 0:
        all_pass = False

    print("\n" + "=" * 60)
    if all_pass:
        print(" [SUCCESS] All Syntheprise Quality Gates PASSED!")
        print("=" * 60)
        sys.exit(0)
    else:
        print(" [WARNING] Quality Gate completed with issues. Please review logs above.")
        print("=" * 60)
        sys.exit(1)

if __name__ == "__main__":
    run_quality_gate()
