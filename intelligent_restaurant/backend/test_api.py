import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    print("=" * 60)
    print("测试健康检查端点")
    print("=" * 60)
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ 状态码: {response.status_code}")
        print(f"✅ 响应: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_root():
    print("\n" + "=" * 60)
    print("测试根端点")
    print("=" * 60)
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ 状态码: {response.status_code}")
        print(f"✅ 响应: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_rag_query():
    print("\n" + "=" * 60)
    print("测试RAG查询端点")
    print("=" * 60)
    try:
        payload = {
            "query": "餐厅有什么特色菜？"
        }
        response = requests.post(f"{BASE_URL}/api/rag/query", json=payload)
        print(f"✅ 状态码: {response.status_code}")
        result = response.json()
        print(f"✅ 响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_delivery():
    print("\n" + "=" * 60)
    print("测试配送范围检查端点")
    print("=" * 60)
    try:
        payload = {
            "address": "北京市海淀区中关村大街1号",
            "travel_mode": 2
        }
        response = requests.post(f"{BASE_URL}/api/delivery", json=payload)
        print(f"✅ 状态码: {response.status_code}")
        result = response.json()
        print(f"✅ 响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_chat():
    print("\n" + "=" * 60)
    print("测试智能对话端点")
    print("=" * 60)
    try:
        payload = {
            "query": "我想吃一些辣的菜",
            "history": []
        }
        response = requests.post(f"{BASE_URL}/api/chat", json=payload)
        print(f"✅ 状态码: {response.status_code}")
        result = response.json()
        print(f"✅ 响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

def test_menu_list():
    print("\n" + "=" * 60)
    print("测试菜单列表端点")
    print("=" * 60)
    try:
        response = requests.get(f"{BASE_URL}/api/menu/list")
        print(f"✅ 状态码: {response.status_code}")
        result = response.json()
        print(f"✅ 响应: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return True
    except Exception as e:
        print(f"❌ 失败: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("智能餐厅管理系统 - API测试")
    print("=" * 60)
    
    results = []
    
    results.append(("健康检查", test_health()))
    results.append(("根端点", test_root()))
    results.append(("RAG查询", test_rag_query()))
    results.append(("配送范围检查", test_delivery()))
    results.append(("智能对话", test_chat()))
    results.append(("菜单列表", test_menu_list()))
    
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{name}: {status}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    print("=" * 60)
