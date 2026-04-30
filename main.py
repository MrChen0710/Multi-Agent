import subprocess
from typing import Dict
from openai import OpenAI

client = OpenAI(api_key="YOUR_API_KEY")

def ask_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
    return response.choices[0].message.content

def planner_agent(requirement: str) -> str:
    prompt = f"""你是软件架构师，请拆解需求：
{requirement}
"""
    return ask_llm(prompt)

def coder_agent(requirement: str, plan: str) -> str:
    prompt = f"""生成Python代码：
需求：{requirement}
设计：{plan}
"""
    return ask_llm(prompt)

def tester_agent(code: str) -> str:
    prompt = f"""生成pytest测试：
{code}
"""
    return ask_llm(prompt)

def run_tests():
    result = subprocess.run(["pytest"], capture_output=True, text=True)
    return result.returncode == 0, result.stdout + result.stderr

def fixer_agent(code: str, error: str) -> str:
    prompt = f"""修复代码：
代码：{code}
错误：{error}
"""
    return ask_llm(prompt)

def run_pipeline(requirement: str):
    plan = planner_agent(requirement)
    code = coder_agent(requirement, plan)

    with open("app.py", "w", encoding="utf-8") as f:
        f.write(code)

    test_code = tester_agent(code)
    with open("test_app.py", "w", encoding="utf-8") as f:
        f.write(test_code)

    for _ in range(3):
        success, output = run_tests()
        if success:
            print("测试通过")
            break
        code = fixer_agent(code, output)
        with open("app.py", "w", encoding="utf-8") as f:
            f.write(code)

if __name__ == "__main__":
    run_pipeline("实现一个计算器类")
