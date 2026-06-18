
import sys
from pathlib import Path
from typing import Optional

from pydantic import Field, create_model

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from langchain.tools import BaseTool

from utils.log_utils import log
from utils.db_utils import MySQLDatabaseManager


class ListTablesTool(BaseTool):
    """A tool to list all tables and their comments in the database."""
    name: str = "sql_db_list_tables" 
    description: str = "List all tables and their comments in the database."

    db_manager: MySQLDatabaseManager
    
    def _run(self) -> str:
        try: 
            tables_info = self.db_manager.get_tables_with_comments()
            result = f"数据库中共有 {len(tables_info)} 张表:\n\n"
            for i, table_info in enumerate(tables_info):
                table_name = table_info['table_name']
                table_comment = table_info['table_comment'] or "(无描述)"
                result += f"{i + 1}. 表名: {table_name}\n  描述: {table_comment}\n"
            return result
        
        except Exception as e:
            log.exception(e)
            return f"列出表时出错: {str(e)}"
        
    async def _arun(self) -> str:
        return self._run()  # For simplicity, we can just call the synchronous version here.
    
class TableSchemaTool(BaseTool):
    """A tool to get the schema information of specified tables."""
    name: str = "sql_db_table_schema"
    description: str ="获得MySQL数据库中指定表的详细模式信息，包含列定义、主键、外键等。输入应为逗号分隔的表名列表。例如: 't_user_role, t_usermodel'。如果不提供表名，则返回所有表的模式信息。"
    
    db_manager: MySQLDatabaseManager

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.args_schema = create_model("TableSchemaToolArgs", table_names=(Optional[str], Field(..., description="逗号分隔的表名列表，例如: 't_user_role, t_usermodel'，如果不提供则返回所有表的模式信息。" )))
    
    def _run(self, table_names: Optional[str] = None) -> str:
        try:
            table_list = None
            if table_names:
                table_list = [name.strip() for name in table_names.split(",") if name.strip()]
            schema_info = self.db_manager.get_table_schema(table_list)
            return schema_info if schema_info else "未找到指定表。"
        
        except Exception as e:
            log.exception(e)
            return f"获取表模式信息时出错: {str(e)}"
        
    async def _arun(self, table_names: Optional[str]) -> str:
        return self._run(table_names)  # For simplicity, we can just call the synchronous version here.

class SQLQueryTool(BaseTool):
    """A tool to execute a SQL query."""
    name: str = "sql_db_query"
    description: str = "在MySQL数据库上执行安全的SELECT查询并返回结果。输入应为一个有效的SQL SELECT语句。"

    db_manager: MySQLDatabaseManager

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.args_schema = create_model("SQLQueryToolArgs", query=(str, Field(description="一个有效的SQL SELECT语句")))
    
    def _run(self, query: str) -> str:
        try:
            result = self.db_manager.execute_query(query)
            return result if result else "查询执行成功，但没有返回结果。"
        
        except Exception as e:
            log.exception(e)
            return f"执行SQL查询时出错: {str(e)}"
        
    async def _arun(self, query: str) -> str:
        return self._run(query)  # For simplicity, we can just call the synchronous version here.

class SQLQueryCheckerTool(BaseTool):
    """A tool to check the syntax of a SQL query."""
    name: str = "sql_db_query_checker"
    description: str = "检查SQL查询的语法正确性，确保它符合SQL标准。输入应为一个SQL查询语句。"

    db_manager: MySQLDatabaseManager

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.args_schema = create_model("SQLQueryCheckerToolArgs", query=(str, Field(description="一个SQL查询语句")))

    def _run(self, query: str) -> str:
        try:
            result = self.db_manager.validate_query(query)
            return result
        except Exception as e:
            return f"检查查询语法时有误: {str(e)}"

    async def _arun(self, query: str) -> str:
        return self._run(query)  # For simplicity, we can just call the synchronous version here.

if __name__ == "__main__":
        # Example usage
    username = "root"
    password = "123456"
    host = "127.0.0.1"
    port = 3306
    database_name = "agent_test_db"

    connection_string = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database_name}"
    db_manager = MySQLDatabaseManager(connection_string)

    # tool = ListTablesTool(db_manager=db_manager)  # 测试列出表工具
    # print(tool.invoke({}))

    # tool = TableSchemaTool(db_manager=db_manager)  # 测试获取表模式信息工具
    # print(tool.invoke({"table_names": "t_user_role, t_usermodel"}))

    # tool = SQLQueryTool(db_manager=db_manager)  # 测试执行SQL查询工具
    # print(tool.invoke({"query": "SELECT * FROM t_usermodel"}))

    tool = SQLQueryCheckerTool(db_manager=db_manager)  # 测试SQL查询语法检查工具
    print(tool.invoke({"query": "select from t_usermodel"}))



