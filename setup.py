#!/usr/bin/env python3
"""
Setup script for Meta Advertising Spend Tracker
This script helps users configure the project with their sensitive information.
"""
import os
import shutil
from pathlib import Path

def main():
    print("🔧 Meta Advertising Spend Tracker Setup")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("main.py"):
        print("❌ Error: Please run this script from the project root directory")
        return
    
    # Step 1: Create .env.example from templates/env_example.txt
    if os.path.exists("templates/env_example.txt") and not os.path.exists(".env.example"):
        shutil.copy("templates/env_example.txt", ".env.example")
        print("✅ Created .env.example from template")
    
    # Step 2: Create .env if it doesn't exist
    if not os.path.exists(".env"):
        if os.path.exists(".env.example"):
            shutil.copy(".env.example", ".env")
            print("✅ Created .env file from .env.example")
            print("📝 Please edit .env with your actual API credentials")
        else:
            print("❌ Error: .env.example not found")
            return
    
    # Step 3: Create config.yaml from template if it doesn't exist
    if not os.path.exists("config.yaml"):
        if os.path.exists("templates/config_template.yaml"):
            shutil.copy("templates/config_template.yaml", "config.yaml")
            print("✅ Created config.yaml from template")
            print("📝 Please edit config.yaml with your client information")
        else:
            print("❌ Error: templates/config_template.yaml not found")
            return
    
    # Step 4: Create daily_targets.csv from example if it doesn't exist
    targets_path = Path("target/daily_targets.csv")
    if not targets_path.exists():
        example_path = Path("target/daily_targets_example.csv")
        if example_path.exists():
            shutil.copy(example_path, targets_path)
            print("✅ Created target/daily_targets.csv from example")
            print("📝 Please edit target/daily_targets.csv with your actual targets")
        else:
            print("❌ Error: target/daily_targets_example.csv not found")
            return
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Edit .env with your Meta API credentials")
    print("2. Edit config.yaml with your client information")
    print("3. Edit target/daily_targets.csv with your daily targets")
    print("4. Run: pip install -r requirements.txt")
    print("5. Test with: python main.py --help")

if __name__ == "__main__":
    main()
