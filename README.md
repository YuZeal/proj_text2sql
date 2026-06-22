# proj_text2sql

## 项目简介

这是一个简单的 text-to-SQL 代理项目；主要用于把自然语言查询转换成 SQL 并与数据库交互。

![Web UI](assets/web_UI.png)

## 目录结构（关键文件）

- `app.py` — Web UI入口，提供用户交互界面。
- `agent.py` — 核心代理逻辑。
- `tools/text2sql_tools.py` — text2sql相关工具与转换逻辑。
- `utils/db_utils.py` — 数据库连接与执行工具。
- `utils/env_utils.py` — 环境变量与配置加载工具。
- `utils/log_utils.py` — 日志相关工具。
- `logs/` — 存放运行时日志的目录。

## 运行环境

建议使用已配置好的 Python 环境。

```bash
pip install -r requirements.txt
```

激活 conda 环境并运行示例：

```bash
conda activate langchain_v1.2
streamlit run app.py
```

## 配置说明

请在运行前确认已正确配置数据库连接和任何需要的 API key（可通过 `utils/env_utils.py` 或环境变量设置）。

## 使用提示

- 查看或调整日志级别与输出，请检查 `utils/log_utils.py`。
- 如需调试 text-to-SQL 的生成逻辑，优先阅读 `tools/text2sql_tools.py`。

## 许可

个人练习项目，无特别许可声明。
