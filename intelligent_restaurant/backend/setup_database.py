import sys
import os
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from dotenv import load_dotenv
import mysql.connector

load_dotenv()

def test_mysql_connection():
    """测试MySQL数据库连接"""
    print("=" * 60)
    print("MySQL数据库连接测试")
    print("=" * 60)
    
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER_NAME", "root")
    password = os.getenv("MYSQL_USER_PASSWORD", "")
    db_name = os.getenv("MYSQL_DB_NAME", "menu")
    
    print(f"\n配置信息:")
    print(f"  主机: {host}")
    print(f"  端口: {port}")
    print(f"  用户: {user}")
    print(f"  密码: {'*' * len(password) if password else '(空)'}")
    print(f"  数据库: {db_name}")
    
    try:
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            charset='utf8mb4'
        )
        print(f"\n✅与其他MySQL服务器连接成功！")
        
        cursor = connection.cursor()
        
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"✅数据库 '{db_name}' 创建成功（如果不存在）")
        
        cursor.execute(f"USE {db_name}")
        print(f"✅已切换到数据库 '{db_name}'")
        
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        if tables:
            print(f"\n当前数据库中的表:")
            for table in tables:
                print(f"  - {table[0]}")
        else:
            print(f"\n数据库 '{db_name}' 中还没有表，需要导入数据")
        
        cursor.close()
        connection.close()
        
        return True
        
    except mysql.connector.Error as e:
        print(f"\n❌MySQL连接失败: {e}")
        print(f"\n请检查以下配置:")
        print(f"  1. MySQL服务是否已启动")
        print(f"  2. 用户名和密码是否正确")
        print(f"  3. 主机地址和端口是否正确")
        return False

def import_sql_file():
    """导入SQL文件"""
    print("\n" + "=" * 60)
    print("导入SQL数据文件")
    print("=" * 60)
    
    sql_file = Path(__file__).parent.parent / "database" / "menu.sql"
    
    if not sql_file.exists():
        print(f"❌SQL文件不存在: {sql_file}")
        return False
    
    print(f"\nSQL文件路径: {sql_file}")
    
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER_NAME", "root")
    password = os.getenv("MYSQL_USER_PASSWORD", "")
    db_name = os.getenv("MYSQL_DB_NAME", "menu")
    
    try:
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db_name,
            charset='utf8mb4'
        )
        
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        cursor = connection.cursor()
        
        statements = []
        current_statement = []
        in_delimiter = False
        
        for line in sql_content.split('\n'):
            line = line.strip()
            
            if not line or line.startswith('--') or line.startswith('/*') or line.startswith('*/'):
                continue
            
            if line.upper().startswith('DELIMITER'):
                in_delimiter = True
                continue
            
            if in_delimiter:
                current_statement.append(line)
                if line.endswith(';'):
                    statements.append('\n'.join(current_statement))
                    current_statement = []
                    in_delimiter = False
                continue
            
            current_statement.append(line)
            
            if line.endswith(';'):
                statements.append('\n'.join(current_statement))
                current_statement = []
        
        for statement in statements:
            if statement.strip():
                try:
                    cursor.execute(statement)
                except mysql.connector.Error as e:
                    if "Duplicate" not in str(e):
                        print(f"警告: {e}")
        
        connection.commit()
        
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        
        print(f"\n✅数据导入成功！")
        print(f"\n数据库 '{db_name}' 中的表:")
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
            count = cursor.fetchone()[0]
            print(f"  - {table[0]} ({count} 条记录)")
        
        cursor.close()
        connection.close()
        
        return True
        
    except Exception as e:
        print(f"\n❌导入失败: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("智能餐厅管理系统 - 数据库设置")
    print("=" * 60)
    
    if test_mysql_connection():
        print("\n是否要导入SQL数据文件？(y/n): ", end="")
        choice = input().strip().lower()
        
        if choice == 'y':
            import_sql_file()
    
    print("\n" + "=" * 60)
    print("设置完成！")
    print("=" * 60)
