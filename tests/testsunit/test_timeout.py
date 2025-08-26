#!/usr/bin/env python3
"""
Test timeout issues with different configurations
"""
from langchain_ollama import ChatOllama
import time

def test_model_timeout(model_name, timeout_val, context_size=2048):
    try:
        print(f"🧪 Testing {model_name} with {timeout_val}s timeout, {context_size} context...")
        
        llm = ChatOllama(
            model=model_name,
            base_url="http://localhost:11500",
            temperature=0,
            num_ctx=context_size,
            num_predict=256,
            timeout=timeout_val,
            keep_alive="10m"
        )
        
        start_time = time.time()
        
        # Simple test prompt
        messages = [{"role": "user", "content": "What are the most popular search terms? Give me a brief 2-sentence answer."}]
        response = llm.invoke(messages)
        
        duration = time.time() - start_time
        print(f"✅ Success in {duration:.1f}s: {response.content[:100]}...")
        return True, duration
        
    except Exception as e:
        duration = time.time() - start_time
        print(f"❌ Failed after {duration:.1f}s: {e}")
        return False, duration

def main():
    print("🚀 Testing Timeout Configurations\n")
    
    # Test different configurations
    configs = [
        ("gpt-oss:20b", 60, 1024),
        ("gpt-oss:20b", 120, 2048),
        ("gpt-oss:20b", 300, 2048),
        ("deepseek-r1:latest", 60, 1024),
        ("deepseek-r1:latest", 120, 2048),
    ]
    
    results = []
    for model, timeout, context in configs:
        success, duration = test_model_timeout(model, timeout, context)
        results.append((model, timeout, context, success, duration))
        print()
    
    print("📊 Summary:")
    for model, timeout, context, success, duration in results:
        status = "✅" if success else "❌"
        print(f"   {status} {model} ({timeout}s, {context}ctx): {duration:.1f}s")
    
    # Find best working config
    working_configs = [r for r in results if r[3]]  # success = True
    if working_configs:
        best = min(working_configs, key=lambda x: x[4])  # shortest duration
        print(f"\n🎯 Best config: {best[0]} with {best[1]}s timeout, {best[2]} context")
    else:
        print("\n⚠️ No configurations worked - check Ollama setup")

if __name__ == "__main__":
    main()