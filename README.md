# proj_text2sql

## 项目简介

这是一个简单的 text-to-SQL 示例代理项目；主要用于展示如何把自然语言查询转换成 SQL 并与数据库交互。项目包含一个主入口 `agent.py`，以及若干工具和实用函数。

## 目录结构（关键文件）

- `agent.py` — 程序入口，启动代理的主逻辑。
- `tools/text2sql_tools.py` — text2sql 相关工具与转换逻辑。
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
python agent.py
```

## 配置说明

请在运行前确认已正确配置数据库连接和任何需要的 API key（可通过 `utils/env_utils.py` 或环境变量设置）。

## 使用提示

- 查看或调整日志级别与输出，请检查 `utils/log_utils.py`。
- 如需调试 text-to-SQL 的生成逻辑，优先阅读 `tools/text2sql_tools.py`。

## 许可

个人练习项目，无特别许可声明。
