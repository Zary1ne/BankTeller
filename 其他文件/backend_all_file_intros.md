# 4.3 后端服务（backend）— 逐文件引入文字

---

> 本节将详细阐述银行柜员系统后端服务的设计与实现。后端采用 Python 语言开发，基于 FastAPI 框架构建 RESTful API，使用 SQLite 作为数据持久化引擎，并集成了基于 Ollama 本地大模型与正则规则引擎的双层 AI 自然语言处理引擎。后端共包含 7 个核心源码文件，涵盖依赖管理、数据模型定义、数据库操作、API 路由、AI 智能代理及模型训练配置等模块。以下将按依赖声明、数据模型层、数据持久层、API 接口层、AI 智能层、模型配置层的顺序，逐一为每个源码文件提供引入说明。

---

## 4.3.1 依赖声明

项目后端的依赖管理文件定义了运行所需的第三方库及其版本约束，是部署运行环境的基础。

---

### 📄 `backend/requirements.txt`

该文件是后端 Python 项目的依赖声明清单，列出了系统运行所需的 4 个核心第三方库：FastAPI（Web 框架，用于构建高性能 RESTful API）、Uvicorn（ASGI 服务器，用于运行 FastAPI 应用）、Pydantic（数据验证与序列化库，FastAPI 依赖其进行请求/响应数据校验）以及 Ollama（本地大语言模型 Python 客户端，用于 AI Agent 的自然语言理解）。其余如 `sqlite3`、`hashlib`、`re`、`json`、`os` 等均为 Python 标准库，无需额外声明。开发者只需执行 `pip install -r requirements.txt` 即可一键完成依赖安装。

---

## 4.3.2 数据模型层

本节涵盖系统中所有 API 接口的请求与响应数据结构定义，利用 Pydantic v2 的类型校验机制确保数据在传输过程中的完整性与合法性。

---

### 📄 `backend/models.py`

该文件是后端的数据模型定义模块，基于 Pydantic v2 的 `BaseModel` 基类和 `Field` 字段约束器，定义了全部 API 接口的请求体与响应体结构。文件共包含 8 个数据模型：`LoginRequest` 和 `LoginResponse` 定义管理员登录的请求与响应格式；`CreateAccountRequest` 定义开户请求（含户主姓名、身份证号、手机号、初始存款金额等字段，并设置了长度与范围约束）；`DepositRequest`、`WithdrawRequest` 和 `TransferRequest` 分别定义存款、取款和转账的请求结构，均通过 `gt=0` 约束金额必须为正数；`ApiResponse` 是通用响应封装模型，包含 `success`（操作是否成功）、`message`（提示信息）和 `data`（可选的业务数据，支持字典或列表类型）三个字段。FastAPI 框架在接收请求时会自动依据这些模型进行数据校验，不合法的请求将在进入业务逻辑前被拦截并返回 422 错误。

---

## 4.3.3 数据持久层

本节涵盖系统与 SQLite 数据库之间的所有交互逻辑，包括数据库表结构定义、初始化、账户管理、交易操作及统计查询等数据访问操作。

---

### 📄 `backend/database.py`

该文件是系统的数据持久层核心模块，使用 Python 标准库 `sqlite3` 实现所有数据库操作，无需安装额外的数据库服务。模块管理三张核心数据表：`admins`（管理员表，存储用户名与 SHA256 哈希密码）、`accounts`（银行账户表，存储卡号、户主姓名、身份证号、手机号、余额及锁定状态）和 `transactions`（交易记录表，记录每笔交易的类型、金额、交易后余额、关联账号及描述信息）。

模块的核心函数包括：`init_db()` 负责数据库初始化（建表、字段迁移、创建默认管理员 admin/admin123）；`luhn_checksum()` 和 `generate_card_number()` 实现了标准 Luhn 算法，生成以 621700 为前缀的 19 位银联标准卡号；`create_account()` 执行开户操作并自动生成唯一卡号；`deposit()`、`withdraw()` 和 `transfer()` 分别实现存款、取款和转账三大核心交易操作，其中转账会在转入和转出双方各写入一条交易记录；`get_statistics()` 聚合查询系统总账户数、总余额、总交易数及今日交易数等统计指标。此外，模块还提供了账户信息更新、锁定/解锁、销户、按姓名/卡号/ID 多维度查询等辅助函数。数据库连接统一通过 `get_connection()` 获取，并开启 `row_factory` 支持字典式字段访问和外键约束。

---

## 4.3.4 API 接口层

本节涵盖系统的 HTTP API 主入口，基于 FastAPI 框架定义所有对外暴露的 RESTful 接口，是前端与后端交互的唯一通道。

---

### 📄 `backend/main.py`

该文件是后端服务的 FastAPI 主入口，也是整个系统的 HTTP API 路由中枢。文件创建了一个标题为"银行柜员系统 API"的 FastAPI 应用实例，配置了 CORS 中间件（允许所有来源跨域访问，便于前后端分离开发），并在应用启动时自动调用 `init_db()` 初始化数据库。

该文件共定义了 16 个 API 端点，按业务领域可分为五大类：管理员认证（`POST /api/login`）、账户管理（开户 `POST /api/accounts`、列表查询 `GET /api/accounts`、详情查询 `GET /api/accounts/{id}`、信息修改 `PUT /api/accounts/{id}`、锁定/解锁 `PUT /api/accounts/{id}/lock|unlock`、销户 `DELETE /api/accounts/{id}`）、交易操作（存款 `POST /api/accounts/{id}/deposit`、取款 `POST /api/accounts/{id}/withdraw`、转账 `POST /api/accounts/{id}/transfer`）、记录查询（单账户交易记录 `GET /api/accounts/{id}/transactions`、全部交易记录 `GET /api/transactions`、系统统计 `GET /api/statistics`）以及 AI 智能代理（`POST /api/agent`）。所有业务接口均统一返回 `ApiResponse` 模型（success + message + data 三字段结构），存款、取款、转账操作前会校验账户是否存在、是否被锁定、余额是否充足，异常情况通过 `HTTPException` 抛出带中文描述的错误信息。文件还内联定义了 `UpdateAccountRequest`（更新账户信息）和 `AgentRequest`（AI Agent 请求）两个补充数据模型。服务通过 `uvicorn main:app --reload --host 0.0.0.0 --port 8000` 启动，运行在 8000 端口。

---

## 4.3.5 AI 智能层

本节涵盖系统最具创新性的 AI 自然语言处理引擎，负责将柜员输入的自然语言指令解析为结构化操作命令并执行，是 AI 助手功能的后端核心。

---

### 📄 `backend/agent.py`

该文件是系统的 AI Agent 自然语言处理引擎，也是整个后端最复杂、代码量最大的模块（706 行）。其核心设计采用**双层解析策略**：优先使用基于 Python 正则表达式的规则引擎进行指令匹配（快速、准确率近 100%），当规则无法识别时自动降级到 Ollama 本地大模型（bank-teller，基于 qwen2.5:3b）进行自然语言理解，兼顾了处理速度、识别准确度和语义泛化能力。

模块的 `process_message()` 是统一入口函数，接收用户原始文本消息，依次执行：解析（规则优先 → Ollama 降级 → 兜底帮助提示）、执行（调用 database 层函数完成实际业务操作）、格式化（将操作结果转换为前端可渲染的结构化数据）。规则解析引擎 `parse_message()` 通过大量正则表达式匹配 14 种银行操作类型（查询统计、列出账户、搜索、查看详情、开户、修改、存款、取款、转账、锁定、解锁、销户、交易记录、所有交易），支持中英文混合输入。模块还实现了两大特色功能：`parse_chinese_number()` 支持中文数字解析（如"五百"→500、"3.5万"→35000、"一万"→10000），`smart_find_account()` 实现万能账户目标解析（依次尝试数字 ID → 卡号 → 账号 → 中英文姓名模糊匹配）。Ollama 集成部分通过 `parse_with_ollama()` 调用本地 Ollama 服务，设置 temperature=0.0 确保输出稳定，并自动处理模型返回中可能包含的 Markdown 代码块包裹问题。整个模块在 Ollama 未安装时自动退化为纯规则引擎模式，保证系统的健壮性。

---

## 4.3.6 模型配置与训练数据

本节涵盖 Ollama 自定义模型的配置文件及对应的 AI 训练数据，二者共同定义了银行柜员 AI 助手的行为规范与理解能力。

---

### 📄 `backend/Modelfile`

该文件是 Ollama 的自定义模型配置文件，用于创建名为 `bank-teller` 的银行柜员 AI 助手模型。模型基于 `qwen2.5:3b`（通义千问 2.5 的 30 亿参数版本，支持中英文双语，轻量快速，适合本地部署），温度参数设为 0.0 以确保输出稳定可预测。文件内容由三部分构成：第一部分是 `FROM` 和 `PARAMETER` 指令，声明基础模型与推理参数（num_predict=300、top_p=0.9、repeat_penalty=1.1）；第二部分是 `SYSTEM` 指令，定义了 AI 角色为"银行柜员助手"，并规定了 14 种可用操作的 JSON 输出格式规范和 10 条重要规则（如只输出 JSON、金额处理方式、target 格式约定、同义词映射等）；第三部分是内嵌的 110 余条 few-shot 训练示例，覆盖全部 14 种操作类型的中英文自然语言表达，包括"查看统计""给张三存500""从账户1转1000到账户2""锁定账户3"等各种口语化指令及其对应的 JSON 操作映射。通过 `ollama create bank-teller -f Modelfile` 命令即可一键创建该自定义模型。

---

### 📄 `backend/training_data.txt`

该文件是 AI Agent 的训练数据参考文件，以紧凑的单行格式（`用户: 输入 → {"action":"..."}`）记录了与 Modelfile System Prompt 中完全相同的 110 余条自然语言指令到 JSON 操作的映射示例。文件开头定义了 15 种可用操作的 JSON 格式规范和 6 条解析规则（target 格式约定、中文数字单位处理、同义词映射、礼貌用语过滤等），随后按操作类型分组列出全部训练样本，覆盖中英文双语、中文数字（如"3.5万""一万二"）、各种口语化表达方式（如"把张三冻结""给李四转1万"）以及多模式转账句式。该文件主要作为训练数据的独立参考文档，便于开发者维护和扩充 AI 的指令理解能力，实际模型推理时使用的是 Modelfile 中内嵌的同等内容。

---

> 以上即为后端服务模块的全部源码文件及其功能说明。本节从依赖声明、数据模型、数据持久层、API 接口层、AI 智能层到模型配置，系统性展示了银行柜员系统后端的完整技术架构。各模块之间通过清晰的分层依赖关系紧密协作：FastAPI 主入口接收并路由 HTTP 请求，Pydantic 模型负责数据校验，SQLite 数据库层提供持久化存储，AI Agent 层实现自然语言到业务操作的智能转换。后端整体兼顾了性能、安全性与可扩展性，为前端界面提供了稳定可靠的数据服务支撑。
