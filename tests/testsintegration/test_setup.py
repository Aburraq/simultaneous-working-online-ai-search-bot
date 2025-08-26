#!/usr/bin/env python3
"""
Quick test script to verify Ollama and API setup
"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from dotenv import load_dotenv
from langchain_ollama import ChatOllama

load_dotenv()

def test_ollama():
    """Test Ollama connection and model"""
    print("🧪 Testing Ollama connection...")
    
    try:
        llm = ChatOllama(
            model="gpt-oss:20b", 
            temperature=0, 
            base_url="http://localhost:11500",
            num_gpu=1,
            timeout=30
        )
        
        response = llm.invoke([{"role": "user", "content": "Say 'Ollama is working!' in one sentence."}])
        print(f"✅ Ollama Response: {response.content}")
        return True
        
    except Exception as e:
        print(f"❌ Ollama Error: {e}")
        return False

def test_api_key():
    """Test API key availability"""
    print("🔑 Testing API key...")
    
    api_key = os.getenv("BRIGHTDATA_API_KEY")
    if api_key:
        print(f"✅ API Key found: {api_key[:10]}...{api_key[-10:]}")
        return True
    else:
        print("❌ BRIGHTDATA_API_KEY not found in .env file")
        return False

def main():
    print("🚀 Setup Verification Test\n")
    
    ollama_ok = test_ollama()
    api_ok = test_api_key()
    
    print(f"\n📊 Test Results:")
    print(f"   Ollama: {'✅ Ready' if ollama_ok else '❌ Failed'}")
    print(f"   API Key: {'✅ Ready' if api_ok else '❌ Failed'}")
    
    if ollama_ok and api_ok:
        print("\n🎉 All systems ready! You can run main.py now.")
    else:
        print("\n⚠️ Please fix the issues above before running main.py")

if __name__ == "__main__":
    main()