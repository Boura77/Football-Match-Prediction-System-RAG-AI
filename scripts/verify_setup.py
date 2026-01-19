"""
Setup Verification Script

Run this script to verify your project setup is correct.

Usage:
    python scripts/verify_setup.py
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def check_python_version() -> bool:
    """Check Python version is 3.10+."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python version: {version.major}.{version.minor} (need 3.10+)")
        return False


def check_dependencies() -> bool:
    """Check required packages are installed."""
    required = [
        ("dotenv", "python-dotenv"),
        ("httpx", "httpx"),
        ("anthropic", "anthropic"),
        ("chromadb", "chromadb"),
        ("streamlit", "streamlit"),
        ("pandas", "pandas"),
        ("pydantic", "pydantic"),
    ]
    
    all_installed = True
    
    for module, package in required:
        try:
            __import__(module)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} (pip install {package})")
            all_installed = False
    
    return all_installed


def check_env_file() -> bool:
    """Check .env file exists and has required keys."""
    project_root = Path(__file__).parent.parent
    env_file = project_root / ".env"
    
    if not env_file.exists():
        print("✗ .env file not found")
        print("  Run: cp .env.example .env")
        return False
    
    print("✓ .env file exists")
    
    # Check for required keys
    content = env_file.read_text()
    required_keys = ["FOOTBALL_DATA_API_KEY", "ANTHROPIC_API_KEY"]
    
    all_keys_present = True
    for key in required_keys:
        if key in content and f"{key}=your_" not in content and f"{key}=" in content:
            # Key exists and is not the placeholder
            line = [l for l in content.split("\n") if l.startswith(f"{key}=")][0]
            value = line.split("=", 1)[1].strip()
            if value and not value.startswith("your_"):
                print(f"  ✓ {key} is configured")
            else:
                print(f"  ✗ {key} needs to be set")
                all_keys_present = False
        else:
            print(f"  ✗ {key} not found or not configured")
            all_keys_present = False
    
    return all_keys_present


def check_directory_structure() -> bool:
    """Check project directories exist."""
    project_root = Path(__file__).parent.parent
    
    required_dirs = [
        "src",
        "src/mcp_servers",
        "src/rag",
        "src/prompts",
        "src/agents",
        "src/evaluation",
        "src/utils",
        "data",
        "app",
        "scripts",
        "tests",
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        full_path = project_root / dir_path
        if full_path.exists():
            print(f"✓ {dir_path}/")
        else:
            print(f"✗ {dir_path}/ (missing)")
            all_exist = False
    
    return all_exist


def check_api_connection() -> bool:
    """Test API connection."""
    try:
        from src.utils.api_client import FootballDataClient
        
        client = FootballDataClient()
        competitions = client.get_competitions()
        
        print(f"✓ Football-Data.org API connected ({len(competitions)} competitions)")
        return True
        
    except ValueError as e:
        print(f"✗ API key not configured: {e}")
        return False
    except Exception as e:
        print(f"✗ API connection failed: {e}")
        return False


def main():
    """Run all verification checks."""
    print("\n" + "=" * 50)
    print(" SETUP VERIFICATION")
    print("=" * 50)
    
    results = {}
    
    print("\n[Python Version]")
    results["python"] = check_python_version()
    
    print("\n[Dependencies]")
    results["dependencies"] = check_dependencies()
    
    print("\n[Directory Structure]")
    results["directories"] = check_directory_structure()
    
    print("\n[Environment Configuration]")
    results["env"] = check_env_file()
    
    print("\n[API Connection]")
    results["api"] = check_api_connection()
    
    # Summary
    print("\n" + "=" * 50)
    print(" SUMMARY")
    print("=" * 50)
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {check}: {status}")
    
    print()
    if all_passed:
        print("🎉 All checks passed! You're ready to start development.")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
    
    print()
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
