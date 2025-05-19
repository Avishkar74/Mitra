#!/usr/bin/env python3
# run_integration_tests.py
import asyncio
import os
import sys
import importlib
import argparse
import time
from termcolor import colored
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import necessary test modules
def import_test_module(module_name):
    try:
        return importlib.import_module(module_name)
    except ImportError as e:
        print(f"Error importing {module_name}: {e}")
        return None

def print_header(message):
    """Print a formatted header"""
    print("\n" + colored("="*80, "blue"))
    print(colored(message.center(80), "blue", attrs=["bold"]))
    print(colored("="*80, "blue") + "\n")

def print_result(name, success, message=""):
    """Print a formatted test result"""
    if success:
        status = colored("✓ PASS", "green")
    else:
        status = colored("✗ FAIL", "red")
        
    print(f"{status} {name}")
    if message and not success:
        print(f"     {colored(message, 'red')}")

async def run_credential_tests():
    """Run tests to verify credentials are properly configured"""
    print_header("TESTING CREDENTIALS")
    
    cred_test = import_test_module("test_credentials")
    if not cred_test:
        print_result("Import test_credentials", False, "Failed to import module")
        return False
    
    try:
        result = await cred_test.test_credentials()
        return result
    except Exception as e:
        print_result("Credential Tests", False, f"Error: {e}")
        return False

async def run_gemini_voice_tests():
    """Run tests for Gemini voice integration"""
    print_header("TESTING GEMINI VOICE INTEGRATION")
    
    test_module = import_test_module("test_gemini_voice_integration")
    if not test_module:
        print_result("Import test_gemini_voice_integration", False, "Failed to import module")
        return False
    
    try:
        await test_module.run_tests()
        return True
    except Exception as e:
        print_result("Gemini Voice Tests", False, f"Error: {e}")
        return False

async def run_enhanced_voice_tests():
    """Run tests for enhanced voice integration"""
    print_header("TESTING ENHANCED VOICE INTEGRATION")
    
    test_module = import_test_module("test_enhanced_voice_unit")
    if not test_module:
        print_result("Import test_enhanced_voice_unit", False, "Failed to import module")
        return False
    
    try:
        await test_module.run_tests()
        return True
    except Exception as e:
        print_result("Enhanced Voice Tests", False, f"Error: {e}")
        return False

async def run_websocket_tests():
    """Run tests for WebSocket connection manager"""
    print_header("TESTING WEBSOCKET MANAGER")
    
    # Check if WebSocket manager exists
    try:
        from utils.websocket_manager import WebSocketManager
        print_result("WebSocketManager Import", True)
        
        # Basic instantiation test
        try:
            manager = WebSocketManager()
            print_result("WebSocketManager Instantiation", True)
            return True
        except Exception as e:
            print_result("WebSocketManager Instantiation", False, f"Error: {e}")
            return False
            
    except ImportError:
        print_result("WebSocketManager Import", False, "Module not found")
        return False

async def run_main():
    """Run all tests"""
    parser = argparse.ArgumentParser(description='Run Mitra integration tests')
    parser.add_argument('--credentials', action='store_true', help='Test credentials only')
    parser.add_argument('--gemini', action='store_true', help='Test Gemini integration only')
    parser.add_argument('--enhanced-voice', action='store_true', help='Test enhanced voice integration only')
    parser.add_argument('--websocket', action='store_true', help='Test WebSocket manager only')
    parser.add_argument('--all', action='store_true', help='Run all tests')
    
    args = parser.parse_args()
    
    # If no flags specified, run all tests
    run_all = args.all or not (args.credentials or args.gemini or args.enhanced_voice or args.websocket)
    
    results = {}
    
    # Run appropriate tests
    if run_all or args.credentials:
        results['credentials'] = await run_credential_tests()
        
    if run_all or args.gemini:
        results['gemini'] = await run_gemini_voice_tests()
        
    if run_all or args.enhanced_voice:
        results['enhanced_voice'] = await run_enhanced_voice_tests()
        
    if run_all or args.websocket:
        results['websocket'] = await run_websocket_tests()
    
    # Print summary
    print_header("TEST SUMMARY")
    all_passed = True
    for test, passed in results.items():
        print_result(test.replace('_', ' ').upper(), passed)
        all_passed = all_passed and passed
    
    # Final result
    if all_passed:
        print("\n" + colored("🎉 ALL TESTS PASSED! 🎉", "green", attrs=["bold"]))
        return 0
    else:
        print("\n" + colored("❌ SOME TESTS FAILED", "red", attrs=["bold"]))
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(run_main())
    sys.exit(exit_code)
