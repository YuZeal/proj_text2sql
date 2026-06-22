
import json
from typing import List, Optional

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import SQLAlchemyError

try:
    from utils.log_utils import log
except ModuleNotFoundError:
    from log_utils import log

class MySQLDatabaseManager:
    """A class to manage MySQL database connections and operations."""

    def __init__(self, connection_string: str):
        """
        Initialize the database connection.

        Args:
            connection_string (str): The connection string for the MySQL database.
                mysql+pymysql://username:password@host:port/database_name
        """
        self.connection_string = connection_string
        self.engine = create_engine(self.connection_string, pool_size=5, pool_recycle=3600)
        
    def get_table_names(self) -> list[str]:
        """
        Get all table names in the database
        """
        try:
            # Get the inspector object for the database
            inspector = inspect(self.engine)
            table_names = inspector.get_table_names()
            return table_names
        except Exception as e:
            log.exception(e)
            raise ValueError(f"Failed to get table names: {str(e)}")
        
    def get_tables_with_comments(self) -> List[dict]:
        """
        Get the names and comments of all tables in the database.
        Returns:
            List[dict]: A list of dictionaries, each containing 'table_name' and 'table_comment'.
        """
        try:
            query = text("""
                        SELECT TABLE_NAME, TABLE_COMMENT
                        FROM INFORMATION_SCHEMA.TABLES
                        WHERE TABLE_SCHEMA = DATABASE()
                          AND TABLE_TYPE = 'BASE TABLE'
                        ORDER BY TABLE_NAME
                        """)
            with self.engine.connect() as connection:
                result = connection.execute(query)
                tables_info = [{'table_name': row[0], 'table_comment': row[1]} for row in result]
                return tables_info
            
        except SQLAlchemyError as e:
            log.exception(e)
            raise ValueError(f"Failed to get names and comments of all tables: {str(e)}")

    def get_table_schema(self, table_names: Optional[List[str]] = None) -> str:
        """
        Get the schema information of specified tables (including column comments).
        Args:
            table_names: List of table names. If None, returns schema information for all tables.
        """
        try:
            inspector = inspect(self.engine)
            schema_info = []

            table_to_process = table_names if table_names else self.get_table_names()

            for table_name in table_to_process:
                columns = inspector.get_columns(table_name)
                # 使用 get_pk_constraint 代替已弃用的 get_primary_keys
                pk_constraint = inspector.get_pk_constraint(table_name)
                primary_key = pk_constraint['constrained_columns'] if pk_constraint else []
                foreign_keys = inspector.get_foreign_keys(table_name)
                indexes = inspector.get_indexes(table_name)
    
                table_schema = f"Table: {table_name}\n"
                table_schema += "列信息:\n"

                # 构建表模式描述
                for column in columns:
                    pk_indicator = " (主键)" if column['name'] in primary_key else ""
                    comment = column.get('comment', '无注释')
                    table_schema += f"  - {column['name']} ({column['type']}){pk_indicator}, 注释: {comment}\n"

                if foreign_keys:
                    table_schema += "外键约束:\n"
                    for fk in foreign_keys:
                        table_schema += f"  - {fk['constrained_columns']} -> {fk['referred_table']}({fk['referred_columns']})\n"
                if indexes:
                    table_schema += "索引信息:\n"
                    for idx in indexes:
                        if not idx['name'].startswith('sqlite_'):
                            table_schema += f"  - {idx['name']}:{idx['column_names']} (唯一: {idx['unique']}, 列: {idx['column_names']})\n"
                
                schema_info.append(table_schema)

            return "\n".join(schema_info) if schema_info else "未找到表模式信息。"
        
        except SQLAlchemyError as e:
            log.exception(e)
            raise ValueError(f"Failed to get table schema: {str(e)}")

    def execute_query(self, query: str) -> str:
        """
        Execute a SQL query and return the result
        Args:
            query (str): The SQL query to execute.
        """
        # Check for forbidden keywords in the query to prevent SQL injection
        forbidden_keywords = ["insert", "update", "delete", "drop", "alter", "create", "truncate", "grant"]
        query_lower = query.lower().strip()

        if any(keyword in query_lower for keyword in forbidden_keywords):
            raise ValueError("Query contains forbidden keywords")

        if not query_lower.startswith(("select","with")) and any(
            keyword in query_lower for keyword in forbidden_keywords):
            raise ValueError("Query must start with SELECT or WITH for read-only operations")
        
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text(query))
                # Get the column names from the result
                columns = result.keys()
                # Fetch the first 100 rows of the result, avoid memory issues with large datasets
                rows = result.fetchmany(100)

                if not rows:
                    return "查询结果为空。"
                
                # Format the result as a string
                result_data = []
                for row in rows:
                    row_dict = {}
                    for i, col in enumerate(columns):
                        try:
                            # Check if the value can be serialized to JSON
                            if row[i] is not None:
                                json.dumps(row[i])
                            row_dict[col] = row[i]
                        except (TypeError, ValueError):
                            # If not serializable, convert to string
                            row_dict[col] = str(row[i])
                    result_data.append(row_dict)
                
                return json.dumps(result_data, ensure_ascii=False, indent=2)
        
        except SQLAlchemyError as e:
            log.exception(e)
            raise ValueError(f"Failed to execute the SQL query: {str(e)}")
    
    def validate_query(self, query: str) -> str:
        """
        Validate the syntax of a SQL query.

        Args:
            query (str): The SQL query to validate.
        """
        if not query or not query.strip():
            return "Error: Query is empty."
        
        query_lower = query.lower().strip()
        if not query_lower.startswith(("select", "with")):
            return "Error: Query must start with SELECT or WITH for read-only operations."
        
        try:
            with self.engine.connect() as connection:
                
                if self.engine.dialect.name == 'mysql':
                    # For MySQL, we can use EXPLAIN to validate the query
                    explain_query = text(f"EXPLAIN {query}")
                    
                connection.execute(explain_query)
                return "SQL查询语法正确。（已通过数据库EXPLAIN验证）"

        except Exception as e:
            log.exception(e)
            return f"Error: SQL query syntactic error. {str(e)}"
                

if __name__ == "__main__":
    # Example usage
    username = "root"
    password = "123456"
    host = "127.0.0.1"
    port = 3306
    database_name = "agent_test_db"

    connection_string = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database_name}"
    manager = MySQLDatabaseManager(connection_string)

    # print(manager.get_table_names())
    print(manager.get_tables_with_comments())