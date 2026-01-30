import sys
import os
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

print("=" * 50)
print("测试模块导入")
print("=" * 50)

try:
    print("\n[1/5] 测试配置模块...")
    from config.settings import settings
    print("✅ config.settings 导入成功")
    print(f"   - API_HOST: {settings.api_host}")
    print(f"   - API_PORT: {settings.api_port}")
except Exception as e:
    print(f"❌ config.settings 导入失败: {e}")

try:
    print("\n[2/5] 测试数据库工具...")
    from tools.db_tool import get_db, get_menu_items
    print("✅ tools.db_tool 导入成功")
    try:
        items = get_menu_items()
        print(f"   - 成功获取 {len(items)} 道菜品")
    except Exception as e:
        print(f"   ⚠️  数据库查询失败（可能未配置数据库）: {e}")
except Exception as e:
    print(f"❌ tools.db_tool 导入失败: {e}")

try:
    print("\n[3/5] 测试高德地图工具...")
    from tools.amap_tool import get_delivery_checker
    print("✅ tools.amap_tool 导入成功")
    checker = get_delivery_checker()
    print(f"   - 配配送半径: {checker.config.delivery_radius}米")
except Exception as e:
    print(f"❌ tools.amap_tool 导入失败: {e}")

try:
    print("\n[4/5] 测试RAG工具...")
    from tools.rag_tool import get_rag_manager
    print("✅ tools.rag_tool 导入成功")
    manager = get_rag_manager()
    print(f"   - 向量存储已初始化")
except Exception as e:
    print(f"❌ tools.rag_tool 导入失败: {e}")

try:
    print("\n[5/5] 测试API模块...")
    from api.main import app
    print("✅ api.main 导入成功")
    print(f"   - 应用标题: {app.title}")
    print(f"   - 版本: {app.version}")
except Exception as e:
    print(f"❌ api.main 导入失败: {e}")

print("\n" + "=" * 50)
print("测试完成！")
print("=" * 50)
