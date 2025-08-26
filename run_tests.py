#!/usr/bin/env python3
"""
Test runner script for organized tests
"""

import os
import sys
import subprocess

def run_test(test_path, test_name):
    """Run a single test file"""
    print(f"\n{'='*60}")
    print(f"🧪 Running {test_name}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run([sys.executable, test_path], 
                              capture_output=False, 
                              cwd=os.getcwd())
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error running {test_name}: {e}")
        return False

def main():
    print("🚀 Multi-Source Research Agent - Test Suite")
    
    # Define test categories and files
    tests = {
        "Unit Tests": [
            ("tests/testsunit/test_models.py", "Model Availability Test"),
            ("tests/testsunit/test_timeout.py", "Timeout Configuration Test"),
            ("tests/testsunit/test_fixes.py", "Bug Fixes Verification Test"),
        ],
        "Integration Tests": [
            ("tests/testsintegration/test_setup.py", "Complete Setup Test"),
        ],
        "Diagnostic Tests": [
            ("tests/testsdiagnostics/test_api_config.py", "API Configuration Test"),
            ("tests/testsdiagnostics/test_zones.py", "Zone Discovery Test"),
        ]
    }
    
    results = {}
    
    for category, test_list in tests.items():
        print(f"\n🔍 {category}")
        print("-" * 40)
        
        category_results = []
        for test_path, test_name in test_list:
            if os.path.exists(test_path):
                success = run_test(test_path, test_name)
                category_results.append((test_name, success))
            else:
                print(f"⚠️ Test file not found: {test_path}")
                category_results.append((test_name, False))
        
        results[category] = category_results
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 TEST SUMMARY")
    print(f"{'='*60}")
    
    total_tests = 0
    passed_tests = 0
    
    for category, category_results in results.items():
        print(f"\n{category}:")
        for test_name, success in category_results:
            status = "✅ PASS" if success else "❌ FAIL"
            print(f"  {status} {test_name}")
            total_tests += 1
            if success:
                passed_tests += 1
    
    print(f"\n📈 Overall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed!")
    else:
        print("⚠️ Some tests failed - check output above")

if __name__ == "__main__":
    main()