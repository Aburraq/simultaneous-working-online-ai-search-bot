#!/usr/bin/env python3
"""
Test both models quickly
"""
from langchain_ollama import ChatOllama

def test_model(model_name, test_prompt="Hello, respond with just 'OK'"):
    try:
        print(f"🧪 Testing {model_name}...")
        llm = ChatOllama(
            model=model_name,
            base_url="http://localhost:11500",
            temperature=0,
            timeout=30
        )
        
        response = llm.invoke([{"role": "user", "content": test_prompt}])
        print(f"✅ {model_name}: {response.content[:50]}...")
        return True
    except Exception as e:
        print(f"❌ {model_name} failed: {e}")
        return False

def main():
    print("🚀 Testing Models\n")
    
    big_ok = test_model("gpt-oss:20b")
    small_ok = test_model("deepseek-r1:latest")
    
    print(f"\n📊 Results:")
    print(f"   Big Model (gpt-oss:20b): {'✅' if big_ok else '❌'}")
    print(f"   Small Model (deepseek-r1): {'✅' if small_ok else '❌'}")
    
    if big_ok and small_ok:
        print("\n🎉 Both models ready!")
    else:
        print("\n⚠️ Some models have issues")

if __name__ == "__main__":
    main()