#!/usr/bin/env python3
"""
GitHub Setup Script
Automates the process of adding the AI Evaluator project to GitHub
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=".")
        if result.returncode == 0:
            print(f"[OK] {description} - SUCCESS")
            return True
        else:
            print(f"[FAIL] {description} - FAILED")
            print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"[ERROR] {description} - ERROR: {e}")
        return False

def check_git_installed():
    """Check if Git is installed"""
    try:
        result = subprocess.run(["git", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"[OK] Git found: {result.stdout.strip()}")
            return True
        else:
            print("[FAIL] Git not found. Please install Git first.")
            return False
    except FileNotFoundError:
        print("[FAIL] Git not found. Please install Git first.")
        return False

def initialize_git_repo():
    """Initialize Git repository"""
    if Path(".git").exists():
        print("[OK] Git repository already exists")
        return True
    
    return run_command("git init", "Initializing Git repository")

def add_files_to_git():
    """Add all files to Git"""
    return run_command("git add .", "Adding files to Git")

def create_initial_commit():
    """Create initial commit"""
    return run_command(
        'git commit -m "Initial commit: AI Evaluator System with Llama API integration"',
        "Creating initial commit"
    )

def setup_github_remote():
    """Instructions for GitHub setup"""
    print("\n📋 GitHub Setup Instructions:")
    print("=" * 40)
    print("1. Create a new repository on GitHub:")
    print("   - Go to https://github.com/new")
    print("   - Repository name: ai-evaluator")
    print("   - Description: AI-powered code evaluation system")
    print("   - Make it Public or Private")
    print("   - DO NOT initialize with README (we have one)")
    print()
    print("2. Add remote repository:")
    print("   git remote add origin https://github.com/YOUR_USERNAME/ai-evaluator.git")
    print("   (Replace YOUR_USERNAME with your GitHub username)")
    print()
    print("3. Push to GitHub:")
    print("   git push -u origin main")
    print()
    print("4. Your repository will be live at:")
    print("   https://github.com/YOUR_USERNAME/ai-evaluator")

def check_repository_status():
    """Check current repository status"""
    print("\n📊 Repository Status:")
    print("=" * 30)
    
    # Check if it's a git repo
    if not Path(".git").exists():
        print("❌ Not a Git repository")
        return False
    
    # Check git status
    try:
        result = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True)
        if result.returncode == 0:
            if not result.stdout.strip():
                print("✅ Working directory clean")
            else:
                print("📝 Uncommitted changes:")
                for line in result.stdout.strip().split('\n'):
                    if line:
                        status = line[0]
                        file = line[3:]
                        if status == '??':
                            print(f"  🆕 {file} (untracked)")
                        elif status == 'M':
                            print(f"  📝 {file} (modified)")
                        elif status == 'A':
                            print(f"  ➕ {file} (added)")
            return True
        else:
            print("❌ Could not check Git status")
            return False
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return False

def show_project_summary():
    """Show project summary"""
    print("\nProject Summary:")
    print("=" * 30)
    print("Project: AI Evaluator System")
    print("Technology: Python + FastAPI + MongoDB + Llama API")
    print("Features: Code evaluation, prompt analysis, real-time battles")
    print("Files ready for GitHub:")
    
    # Count Python files
    python_files = list(Path(".").rglob("*.py"))
    print(f"   Python files: {len(python_files)}")
    
    # Count directories
    dirs = [d for d in Path(".").iterdir() if d.is_dir() and not d.name.startswith('.')]
    print(f"   Directories: {len(dirs)}")
    
    # Check for key files
    key_files = ["README.md", "requirements.txt", ".gitignore", ".env.example"]
    for file in key_files:
        if Path(file).exists():
            print(f"   [OK] {file}")
        else:
            print(f"   [MISSING] {file}")

def main():
    """Main setup function"""
    print("GitHub Setup for AI Evaluator")
    print("=" * 50)
    
    # Show project summary
    show_project_summary()
    
    # Check Git installation
    if not check_git_installed():
        print("\nPlease install Git first:")
        print("   - Windows: https://git-scm.com/download/win")
        print("   - Mac: https://git-scm.com/download/mac")
        print("   - Linux: sudo apt-get install git")
        return False
    
    # Initialize Git repository
    if not initialize_git_repo():
        return False
    
    # Add files to Git
    if not add_files_to_git():
        return False
    
    # Create initial commit
    if not create_initial_commit():
        return False
    
    # Check repository status
    check_repository_status()
    
    # Show GitHub setup instructions
    setup_github_remote()
    
    print("\nSetup Complete!")
    print("=" * 30)
    print("Your AI Evaluator project is ready for GitHub!")
    print("Follow the instructions above to push to GitHub.")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
