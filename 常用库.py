# # 常用库：requests、json、pydantic、python-dotenv
# # 这四个库是 AI Agent 开发的"地基"：
# #   - requests：调用 LLM API、外部工具 API
# #   - json：解析 LLM 返回的结构化数据
# #   - pydantic：验证数据格式，防止 LLM 返回脏数据导致程序崩溃
# #   - python-dotenv：管理 API Key 等敏感信息
#
# # 安装：
# # pip install requests pydantic python-dotenv
#
#
# # =====================================================
# # 一、requests：发送 HTTP 请求
# # =====================================================
# # 几乎所有 LLM API（Claude、OpenAI、Gemini）都通过 HTTP 调用
# # 即使用 SDK，底层也是 requests
#
# import requests
#
# # 1) GET 请求：获取数据
# # 比如查询一个公开 API
# res = requests.get("https://api.github.com/users/anthropics")
# print(res.status_code)   # 200 表示成功
# print(res.headers)       # 响应头
# # print(res.text)        # 响应体（字符串）
# # print(res.json())      # 自动解析成字典（前提是返回 JSON）
#
# data = res.json()
# print(data["login"])     # anthropics
#
#
# # 2) GET 带查询参数（?key=value）
# # 不要手动拼字符串，用 params 参数，requests 会自动编码
# params = {"q": "AI agent", "page": 1}
# res = requests.get("https://api.github.com/search/repositories", params=params)
# # 实际请求：https://api.github.com/search/repositories?q=AI+agent&page=1
#
#
# # 3) POST 请求：提交数据（调用 LLM 最常用）
# # 调用 Claude API 的典型结构：
# url = "https://api.anthropic.com/v1/messages"
# headers = {
#     "x-api-key": "sk-xxx",                 # 认证
#     "anthropic-version": "2023-06-01",
#     "content-type": "application/json",
# }
# payload = {
#     "model": "claude-opus-4-7",
#     "max_tokens": 1024,
#     "messages": [{"role": "user", "content": "Hello"}],
# }
# # json=payload 会自动序列化成 JSON 字符串并设置 Content-Type
# # 不要用 data=payload（那是表单格式）
# # res = requests.post(url, headers=headers, json=payload)
#
#
# # 4) 超时和错误处理（生产代码必备）
# try:
#     # timeout=10 表示 10 秒未响应就报错，否则程序会一直卡住
#     res = requests.get("https://api.github.com", timeout=10)
#     res.raise_for_status()  # 4xx/5xx 状态码会抛异常
#     data = res.json()
# except requests.Timeout:
#     print("请求超时")
# except requests.HTTPError as e:
#     print(f"HTTP 错误：{e.response.status_code}")
# except requests.RequestException as e:
#     print(f"请求失败：{e}")
#
#
# # 5) Session：复用连接（多次请求同一个 API 时性能更好）
# session = requests.Session()
# session.headers.update({"Authorization": "Bearer xxx"})
# # 后续请求自动带上 headers
# # r1 = session.get("https://api.example.com/a")
# # r2 = session.get("https://api.example.com/b")
#
#
#
#
#
#
# # =====================================================
# # 二、json：JSON 数据序列化与反序列化
# # =====================================================
# # LLM 返回的结构化数据 99% 是 JSON 格式
# # 必须熟练在 Python 字典 ↔ JSON 字符串之间转换
#
# import json
#
# # 1) dumps：Python 对象 → JSON 字符串（写出去）
# data = {"name": "Tom", "age": 20, "skills": ["Python", "AI"]}
# s = json.dumps(data)
# print(s)  # {"name": "Tom", "age": 20, "skills": ["Python", "AI"]}
#
# # 中文不要被转义成 \uXXXX：ensure_ascii=False
# # 缩进美化：indent=2
# s = json.dumps(data, ensure_ascii=False, indent=2)
# print(s)
#
#
# # 2) loads：JSON 字符串 → Python 对象（读进来）
# s = '{"name": "Tom", "age": 20}'
# obj = json.loads(s)
# print(obj["name"])  # Tom
# print(type(obj))    # <class 'dict'>
#
#
# # 3) dump / load：直接操作文件
# # 写入文件
# with open("config.json", "w", encoding="utf-8") as f:
#     json.dump(data, f, ensure_ascii=False, indent=2)
#
# # 读取文件
# with open("config.json", "r", encoding="utf-8") as f:
#     loaded = json.load(f)
# print(loaded)
#
#
# # 4) 处理 LLM 返回的 JSON（实战场景）
# # LLM 经常返回："这是结果：{...}" 这种带前后文的字符串
# # 需要提取其中的 JSON 部分
# llm_output = '''分析结果如下：
# {"sentiment": "positive", "score": 0.95}
# 希望对你有帮助。'''
#
# # 找到第一个 { 和最后一个 } 之间的内容
# start = llm_output.find("{")
# end = llm_output.rfind("}") + 1
# json_str = llm_output[start:end]
# result = json.loads(json_str)
# print(result["sentiment"])  # positive
#
#
# # 5) 常见坑：JSON 不支持的类型
# # - JSON 没有 tuple，会变成 list
# # - JSON 没有 datetime，需要转字符串
# # - JSON 的 key 必须是字符串
# import datetime
# bad = {"time": datetime.datetime.now()}
# # json.dumps(bad)  # TypeError！
# # 解决：转字符串
# good = {"time": datetime.datetime.now().isoformat()}
# print(json.dumps(good))
#
#
#
#
#
#
# # =====================================================
# # 三、pydantic：数据验证（Agent 开发的核心库）
# # =====================================================
# # 为什么极其重要？
# # LLM 返回的数据可能不规范（缺字段、类型错、格式乱）
# # pydantic 帮你"卡住"数据格式，不符合就报错，避免脏数据流入业务
#
# from pydantic import BaseModel, Field, field_validator, ValidationError
# from typing import Optional
#
#
# # 1) 基本用法：定义数据模型
# class User(BaseModel):
#     name: str           # 必填，字符串
#     age: int            # 必填，整数
#     email: Optional[str] = None  # 可选，默认 None
#
# # 创建实例（会自动校验）
# u = User(name="Tom", age=20)
# print(u)            # name='Tom' age=20 email=None
# print(u.name)       # Tom
# print(u.model_dump())  # 转字典：{'name': 'Tom', 'age': 20, 'email': None}
# print(u.model_dump_json())  # 转 JSON 字符串
#
#
# # 2) 自动类型转换 + 校验失败抛错
# u = User(name="Tom", age="20")  # 字符串 "20" 自动转 int
# print(u.age, type(u.age))       # 20 <class 'int'>
#
# try:
#     u = User(name="Tom", age="abc")  # 无法转 int
# except ValidationError as e:
#     print(e)  # 详细错误信息
#
#
# # 3) Field：更精细的约束
# class Product(BaseModel):
#     name: str = Field(min_length=1, max_length=50)
#     price: float = Field(gt=0, description="价格必须大于0")  # gt=greater than
#     tags: list[str] = Field(default_factory=list)            # 默认空列表
#
# try:
#     p = Product(name="", price=-1)  # 同时违反多个约束
# except ValidationError as e:
#     print(e)
#
#
# # 4) 嵌套模型（处理复杂 LLM 输出）
# class Address(BaseModel):
#     city: str
#     zip: str
#
# class UserWithAddress(BaseModel):
#     name: str
#     address: Address  # 嵌套
#
# u = UserWithAddress(name="Tom", address={"city": "Shanghai", "zip": "200000"})
# print(u.address.city)  # Shanghai
#
#
# # 5) 自定义校验器
# class Account(BaseModel):
#     username: str
#     password: str
#
#     @field_validator("password")
#     @classmethod
#     def password_strength(cls, v):
#         if len(v) < 8:
#             raise ValueError("密码至少 8 位")
#         return v
#
# try:
#     Account(username="tom", password="123")
# except ValidationError as e:
#     print(e)
#
#
# # 6) 实战：验证 LLM 返回的结构化数据
# # 让 LLM 返回情感分析结果，用 pydantic 卡格式
# class SentimentResult(BaseModel):
#     sentiment: str = Field(pattern="^(positive|negative|neutral)$")  # 只允许三种值
#     score: float = Field(ge=0, le=1)  # 0~1 之间
#     keywords: list[str]
#
# # 假设 LLM 返回了这段 JSON
# llm_response = '{"sentiment": "positive", "score": 0.95, "keywords": ["good", "love"]}'
#
# # 一行解析 + 校验
# result = SentimentResult.model_validate_json(llm_response)
# print(result.sentiment)  # positive
# print(result.keywords)   # ['good', 'love']
#
# # 如果 LLM 返回的格式错了，比如 sentiment 是 "happy"，会立即报错
# bad_response = '{"sentiment": "happy", "score": 0.95, "keywords": []}'
# result = SentimentResult.model_validate_json(llm_response)
# try:
#     SentimentResult.model_validate_json(bad_response)
# except ValidationError as e:
#     print("LLM 返回格式不对！", e)
#
#
# # 7) Tool use 场景：定义工具的参数 schema
# class WeatherQuery(BaseModel):
#     """查询天气的工具参数"""
#     city: str = Field(description="城市名，如：Shanghai")
#     unit: str = Field(default="celsius", pattern="^(celsius|fahrenheit)$")
#
# # pydantic 模型可以直接生成 JSON Schema，给 LLM 当工具描述
# schema = WeatherQuery.model_json_schema()
# print(json.dumps(schema, indent=2, ensure_ascii=False))
#
#
#
#
#
#
# # =====================================================
# # 四、python-dotenv：环境变量管理
# # =====================================================
# # 为什么重要？
# # API Key 绝对不能写死在代码里（一旦提交到 GitHub 就泄露）
# # 用 .env 文件保存敏感信息，并加入 .gitignore
#
# # 1) 创建 .env 文件（项目根目录），内容如下：
# #    ANTHROPIC_API_KEY=sk-ant-xxx
# #    OPENAI_API_KEY=sk-xxx
# #    DEBUG=true
#
# # 2) 把 .env 加入 .gitignore，避免提交到 git
#
# # 3) 在代码里加载
# from dotenv import load_dotenv
# import os
#
# load_dotenv()  # 默认读取项目根目录的 .env
#
# # 用 os.getenv 读取
# api_key = os.getenv("ANTHROPIC_API_KEY")
# print(api_key)  # sk-ant-xxx（如果 .env 中有）
#
# # 提供默认值，避免 None
# debug = os.getenv("DEBUG", "false")
# # 注意：环境变量都是字符串，需要手动转换
# debug_bool = debug.lower() == "true"
#
#
# # 4) 必填校验：缺 Key 直接报错（比运行到一半才崩好）
# def get_required_env(key: str) -> str:
#     value = os.getenv(key)
#     if not value:
#         raise RuntimeError(f"缺少环境变量：{key}，请检查 .env 文件")
#     return value
#
# # api_key = get_required_env("ANTHROPIC_API_KEY")
#
#
# # 5) 加载指定路径的 .env（多环境配置）
# # load_dotenv(".env.production")
# # load_dotenv(".env.local", override=True)  # override=True 会覆盖系统已有的同名变量
#
#
# # 6) pydantic + dotenv 终极组合：用 BaseSettings 统一管理配置
# # pip install pydantic-settings
# #
# # from pydantic_settings import BaseSettings
# #
# # class Settings(BaseSettings):
# #     anthropic_api_key: str          # 必填，缺了直接报错
# #     openai_api_key: Optional[str] = None
# #     model: str = "claude-opus-4-7"  # 默认值
# #     max_tokens: int = 1024
# #
# #     class Config:
# #         env_file = ".env"
# #
# # settings = Settings()
# # print(settings.anthropic_api_key)  # 自动从 .env 读取并校验类型






# =====================================================
# 五、综合实战：用四个库写一个最小 LLM 调用器
# =====================================================
# 演示这四个库怎么协同工作

import os
import json
import requests
from pydantic import BaseModel, Field, ValidationError
from dotenv import load_dotenv

# 1. 加载 .env
load_dotenv()

# 2. 定义返回数据的 schema
class ChatResponse(BaseModel):
    content: str
    model: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)


def chat(prompt: str) -> ChatResponse:
    """调用 Claude API，返回经过 pydantic 校验的结构化结果"""
    # 3. 从环境变量读 API Key
    api_key = os.getenv("DOUBAO_API_KEY")
    if not api_key:
        raise RuntimeError("请在 .env 中设置 DOUBAO_API_KEY")

    # 4. requests 发请求
    res = requests.post(
        "https://ark.cn-beijing.volces.com/api/v3/responses",
        headers={
            "Authorization": f'Bear {api_key}',
            "content-type": "application/json",
        },
        json={
            "model": "doubao-seed-2-0-lite-260428",
            "input": [
                {
                    "role": "user",
                    "content": [
                        # {
                        #     "type": "input_image",
                        #     "image_url": "https://ark-project.tos-cn-beijing.volces.com/doc_image/ark_demo_img_1.png"
                        # },
                        {
                            "type": "input_text",
                            "text": prompt
                        }
                    ]
                }
            ]
        },
        timeout=30,
    )
    res.raise_for_status()

    # 5. json 解析返回
    data = res.json()

    # 6. pydantic 校验 + 构造对象
    try:
        return ChatResponse(
            content=data["content"][0]["text"],
            model=data["model"],
            input_tokens=data["usage"]["input_tokens"],
            output_tokens=data["usage"]["output_tokens"],
        )
    except (KeyError, ValidationError) as e:
        raise RuntimeError(f"API 返回格式异常：{e}")


result = chat('你是谁，今天是什么日期，今天上海天气怎么样？')
# 使用（需要先在 .env 配好 ANTHROPIC_API_KEY 才能跑）
# resp = chat("用一句话介绍 AI Agent")
# print(resp.content)
# print(f"消耗 token：输入 {resp.input_tokens}，输出 {resp.output_tokens}")


# =====================================================
# 学习建议
# =====================================================
# 1. requests：能熟练写 GET/POST/带 headers/带超时即可，重点理解 res.json()
# 2. json：dumps/loads 反复练，注意 ensure_ascii=False 和 indent
# 3. pydantic：花最多时间在这里！LLM 数据校验全靠它
#    - 必练：BaseModel、Field 约束、嵌套模型、model_validate_json
# 4. python-dotenv：会用 load_dotenv() + os.getenv() 就够了
#
# 推荐练习：
# - 调用一个免费 API（如 https://api.github.com/users/<username>），
#   用 pydantic 定义返回模型，把 API Key 放 .env，整个流程跑通一遍。
