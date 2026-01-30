import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager
from typing import List, Dict, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()


class MySQLConnection:
    _instance = None
    _pool = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        pass

    def _init_pool(self):
        if self._pool is None:
            try:
                self._pool = pooling.MySQLConnectionPool(
                    pool_name="restaurant_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=os.getenv("MYSQL_HOST", "localhost"),
                    port=int(os.getenv("MYSQL_PORT", 3306)),
                    user=os.getenv("MYSQL_USER_NAME", "root"),
                    password=os.getenv("MYSQL_USER_PASSWORD", ""),
                    database=os.getenv("MYSQL_DB_NAME", "menu"),
                    charset="utf8mb4"
                )
            except Exception as e:
                print(f"警告: 无法连接到MySQL数据库: {e}")
                self._pool = None

    @contextmanager
    def get_connection(self):
        self._init_pool()
        if self._pool is None:
            raise Exception("数据库连接失败，请检查配置")
        conn = self._pool.get_connection()
        try:
            yield conn
        finally:
            conn.close()

    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute(query, params or ())
                result = cursor.fetchall()
                return result
            finally:
                cursor.close()

    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(query, params or ())
                conn.commit()
                return cursor.lastrowid
            finally:
                cursor.close()


def get_db():
    return MySQLConnection()


def get_menu_items() -> List[Dict[str, Any]]:
    db = get_db()
    query = """
    SELECT 
        id,
        dish_name,
        price,
        description,
        category,
        spice_level,
        flavor,
        main_ingredients,
        cooking_method,
        is_vegetarian,
        allergens,
        is_available,
        CASE spice_level
            WHEN 0 THEN '不辣'
            WHEN 1 THEN '微辣'
            WHEN 2 THEN '中辣'
            WHEN 3 THEN '重辣'
            ELSE '未知'
        END as spice_text,
        CONCAT('¥', FORMAT(price, 2)) as formatted_price
    FROM menu_items
    WHERE is_available = 1
    ORDER BY category, price
    """
    return db.execute_query(query)


def get_menu_item_by_id(item_id: int) -> Optional[Dict[str, Any]]:
    db = get_db()
    query = """
    SELECT 
        id,
        dish_name,
        price,
        description,
        category,
        spice_level,
        flavor,
        main_ingredients,
        cooking_method,
        is_vegetarian,
        allergens,
        is_available,
        CASE spice_level
            WHEN 0 THEN '不辣'
            WHEN 1 THEN '微辣'
            WHEN 2 THEN '中辣'
            WHEN 3 THEN '重辣'
            ELSE '未知'
        END as spice_text,
        CONCAT('¥', FORMAT(price, 2)) as formatted_price
    FROM menu_items
    WHERE id = %s AND is_available = 1
    """
    result = db.execute_query(query, (item_id,))
    return result[0] if result else None


def search_menu_items(
    category: Optional[str] = None,
    spice_level: Optional[int] = None,
    is_vegetarian: Optional[bool] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None
) -> List[Dict[str, Any]]:
    db = get_db()
    conditions = ["is_available = 1"]
    params = []

    if category:
        conditions.append("category = %s")
        params.append(category)

    if spice_level is not None:
        conditions.append("spice_level = %s")
        params.append(spice_level)

    if is_vegetarian is not None:
        conditions.append("is_vegetarian = %s")
        params.append(1 if is_vegetarian else 0)

    if min_price is not None:
        conditions.append("price >= %s")
        params.append(min_price)

    if max_price is not None:
        conditions.append("price <= %s")
        params.append(max_price)

    query = f"""
    SELECT 
        id,
        dish_name,
        price,
        description,
        category,
        spice_level,
        flavor,
        main_ingredients,
        cooking_method,
        is_vegetarian,
        allergens,
        is_available,
        CASE spice_level
            WHEN 0 THEN '不辣'
            WHEN 1 THEN '微辣'
            WHEN 2 THEN '中辣'
            WHEN 3 THEN '重辣'
            ELSE '未知'
        END as spice_text,
        CONCAT('¥', FORMAT(price, 2)) as formatted_price
    FROM menu_items
    WHERE {' AND '.join(conditions)}
    ORDER BY category, price
    """

    return db.execute_query(query, tuple(params))


def get_menu_items_for_embedding() -> List[Dict[str, Any]]:
    db = get_db()
    query = """
    SELECT 
        id,
        dish_name,
        price,
        description,
        category,
        spice_level,
        flavor,
        main_ingredients,
        cooking_method,
        is_vegetarian
    FROM menu_items
    WHERE is_available = 1
    ORDER BY id
    """
    return db.execute_query(query)
