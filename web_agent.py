"""
第一个 LangChain Agent：能查天气、会算数学的助手
适配 LangChain 1.3.1 + langgraph
使用阿里百炼（通义千问）
"""

import os
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# ==================== 1. 配置 API Key ====================
from dotenv import load_dotenv
load_dotenv()

os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
os.environ["OPENAI_API_BASE"] = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# ==================== 2. 初始化大模型（大脑） ====================
llm = ChatOpenAI(
    model="qwen-turbo",
    temperature=0.7,
)
# ==================== 3. 定义工具 ====================

@tool
def calculate(expression: str) -> str:
    """执行数学计算。参数 expression 是数学表达式，比如 3+5*2。"""
    try:
        result = eval(expression)
        return f"计算结果：{expression} = {result}"
    except Exception as e:
        return f"计算出错：{e}"


@tool
def get_current_time() -> str:
    """获取当前日期和时间。"""
    from datetime import datetime
    return f"现在是 {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}"


@tool
def get_weather(city: str) -> str:
    """查询指定城市的实时天气。参数 city 是城市英文名，比如 Beijing、Shanghai、Tokyo。"""
    import requests
    try:
        # wttr.in 免费天气 API，无需注册
        url = f"https://wttr.in/{city}?format=%C+%t+%h+%w&lang=zh"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            info = response.text.strip()
            return f"{city}实时天气：{info}"
        else:
            return f"抱歉，没有查到 {city} 的天气信息。"
    except Exception as e:
        return f"查询天气失败：{e}。请检查城市名是否正确，例如北京用Beijing，上海用Shanghai。"


@tool
def exchange_rate(from_currency: str, to_currency: str, amount: float = 1.0) -> str:
    """查询实时汇率并换算。参数 from_currency 是原始货币代码（如USD、CNY、JPY），
    to_currency 是目标货币代码，amount 是要换算的金额。"""
    import requests
    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency.upper()}"
        data = requests.get(url, timeout=5).json()
        rate = data['rates'][to_currency.upper()]
        result = amount * rate
        return f"{amount} {from_currency.upper()} = {result:.2f} {to_currency.upper()}（当前汇率：1 {from_currency.upper()} = {rate} {to_currency.upper()}）"
    except Exception as e:
        return f"查询汇率失败：{e}。请检查货币代码是否正确，例如美元是USD，人民币是CNY。"


tools = [calculate, get_current_time, get_weather, exchange_rate]
# ==================== 4. 创建 Agent ====================
agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt="你是一个有用的AI助手，可以用工具帮用户解决问题。重要：查询天气时，必须把城市名转换成英文（北京→Beijing，上海→Shanghai，东京→Tokyo）再调用工具。用中文回答。",
)
# ==================== 5. 运行 ====================
def main():
    print("=" * 50)
    print("🤖 Agent 已启动！输入 'quit' 退出")
    print("试试问：北京天气怎么样？")
    print("=" * 50)

    while True:
        user_input = input("\n你：")
        if user_input.lower() in ["quit", "exit", "退出"]:
            print("再见！")
            break

        # 新版调用方式：invoke 传入 messages 列表
        result = agent.invoke({"messages": [{"role": "user", "content": user_input}]})
        
        # 提取最后一条 AI 回复
        for msg in reversed(result["messages"]):
            if hasattr(msg, "content") and msg.type == "ai":
                print(f"Agent：{msg.content}")
                break
# ... 前面的 import, 模型配置, 工具定义 保持不变 ...

# ==================== 5. 创建 Agent ====================
agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt="你是一个有用的AI助手，可以用工具帮用户解决问题。用中文回答。",
)

# ==================== 6. Web 服务 ====================
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn

app = FastAPI(title="我的 AI 助手")

# 前端页面（直接嵌在代码里，不用另建文件夹）
HTML_CONTENT = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>我的 AI 助手</title>
    <style>
        :root {
            --bg: #f7f8fc;
            --card-bg: #ffffff;
            --text: #1e1e2e;
            --bubble-user: #6c63ff;
            --bubble-ai: #f0f0f5;
            --border: #e0e0e8;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', system-ui, sans-serif;
            background: var(--bg);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }
        .container {
            width: 90%;
            max-width: 700px;
            height: 90vh;
            background: var(--card-bg);
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.08);
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .header {
            padding: 20px 24px;
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .header h1 { font-size: 20px; color: var(--text); }
        .header .badge {
            background: #6c63ff;
            color: white;
            padding: 4px 10px;
            border-radius: 20px;
            font-size: 12px;
        }
        .chat-area {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .bubble {
            max-width: 80%;
            padding: 12px 16px;
            border-radius: 16px;
            line-height: 1.5;
            font-size: 15px;
            animation: fadeIn 0.3s ease;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(8px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .bubble.user {
            background: var(--bubble-user);
            color: white;
            align-self: flex-end;
            border-bottom-right-radius: 4px;
        }
        .bubble.ai {
            background: var(--bubble-ai);
            color: var(--text);
            align-self: flex-start;
            border-bottom-left-radius: 4px;
            white-space: pre-wrap;
        }
        .input-area {
            padding: 16px 20px;
            border-top: 1px solid var(--border);
            display: flex;
            gap: 10px;
        }
        .input-area input {
            flex: 1;
            padding: 12px 16px;
            border: 2px solid var(--border);
            border-radius: 12px;
            font-size: 15px;
            outline: none;
            transition: border 0.3s;
        }
        .input-area input:focus {
            border-color: #6c63ff;
        }
        .input-area button {
            background: #6c63ff;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        .input-area button:hover { background: #5a52e0; }
        .input-area button:disabled { background: #ccc; cursor: not-allowed; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 我的 AI 助手</h1>
            <span class="badge">Agent 在线</span>
        </div>
        <div class="chat-area" id="chatArea">
            <div class="bubble ai">你好！我是你的 AI 助手。我能查天气、算数学题、看时间、计算汇率。试试问我吧！</div>
        </div>
        <div class="input-area">
            <input type="text" id="userInput" placeholder="输入你的问题..." maxlength="200" autofocus>
            <button id="sendBtn">发送</button>
        </div>
    </div>

    <script>
        const chatArea = document.getElementById('chatArea');
        const userInput = document.getElementById('userInput');
        const sendBtn = document.getElementById('sendBtn');

        function addBubble(text, role) {
            const bubble = document.createElement('div');
            bubble.className = `bubble ${role}`;
            bubble.textContent = text;
            chatArea.appendChild(bubble);
            chatArea.scrollTop = chatArea.scrollHeight;
        }

        async function sendMessage() {
            const message = userInput.value.trim();
            if (!message) return;

            addBubble(message, 'user');
            userInput.value = '';
            sendBtn.disabled = true;
            sendBtn.textContent = '思考中...';

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: message })
                });
                const data = await response.json();
                addBubble(data.reply, 'ai');
            } catch (error) {
                addBubble('出错了，请稍后重试 😢', 'ai');
            }

            sendBtn.disabled = false;
            sendBtn.textContent = '发送';
            userInput.focus();
        }

        sendBtn.addEventListener('click', sendMessage);
        userInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter') sendMessage();
        });
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_CONTENT

@app.post("/chat")
async def chat(request: dict):
    user_message = request.get("message", "")
    result = agent.invoke({"messages": [{"role": "user", "content": user_message}]})
    # 提取最后一条 AI 消息
    reply = "抱歉，我没有理解你的问题。"
    for msg in reversed(result["messages"]):
        if hasattr(msg, "content") and msg.type == "ai":
            reply = msg.content
            break
    return {"reply": reply}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)