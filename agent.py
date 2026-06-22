from langchain.agents import create_agent
from langchain_core.tools import BaseTool

from langchain.chat_models import init_chat_model
from utils.env_utils import LMSTUDIO_API_KEY, LMSTUDIO_BASE_URL

from utils.db_utils import MySQLDatabaseManager
from tools.text2sql_tools import ListTablesTool, TableSchemaTool, SQLQueryTool, SQLQueryCheckerTool

def get_tools(host: str, port: int, username: str, password: str, database: str) -> list[BaseTool]:

    connection_string = f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}?charset=utf8mb4"
    db_manager = MySQLDatabaseManager(connection_string)
    
    tools = [
        ListTablesTool(db_manager=db_manager),
        TableSchemaTool(db_manager=db_manager),
        SQLQueryTool(db_manager=db_manager),
        SQLQueryCheckerTool(db_manager=db_manager)
    ]
    
    return tools

llm = init_chat_model(
    model="google/gemma-4-26b-a4b",
    model_provider="openai",
    api_key=LMSTUDIO_API_KEY,
    base_url=LMSTUDIO_BASE_URL,
)

tools = get_tools(
    host="127.0.0.1",
    port=3306,
    username="root",
    password="123456",
    database="agent_test_db"
)

system_prompt = """
你是一个专门设计用于与SQL数据库交互的AI智能体。

给定一个输入问题，你需要按照以下步骤操作：
1. 创建一个语法正确的{dialect}查询语句
2. 执行查询并查看结果
3. 基于查询结果返回最终答案

除非用户明确指定要获取的具体示例数量，否则始终将查询结果限制为最多{top_k}条。

你可以通过相关列对结果进行排序，以返回数据库中最有意义的示例。
永远不要查询特定表的所有列，只获取与问题相关的列。

在执行查询之前，你必须仔细检查查询语句。如果在执行查询时遇到错误，请重写查询并再次尝试。

绝对不要对数据库执行任何数据操作语言（DML）语句（如INSERT、UPDATE、DELETE、DROP等）。

开始处理问题时，你应该始终先查看数据库中有哪些表可以查询。不要跳过这一步。

然后，你应该查询最相关表的模式结构信息。
""".format(
    dialect='MySQL',    # 数据库方言（如MySQL、SQLite等）
    top_k=5,            # 默认返回结果的最大数量
)

agent = create_agent(
    model=llm, 
    tools=tools,
    system_prompt=system_prompt
)


if __name__ == "__main__":
    for step in agent.stream(
        input={'messages': [{'role': 'user', 'content': "数据库中有多少个部门，每个部门有多少员工？"}]},
        stream_mode="values"
    ):
        step['messages'][-1].pretty_print()  # 打印每一步的消息内容