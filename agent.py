import asyncio
from agents import Agent, Runner

# تعريف عميل البرمجة
coding_agent = Agent(
    name="Coding Agent",
    instructions= instructions="You are a professional programmer. Help the user write, improve, and debug code."
)

# تعريف عميل البيانات وتزويده بأداة تنفيذ الكود
data_agent = Agent(
    name="Data Agent",
    instructions= "You are an expert data analyst. Use a Python code runner tool to analyze files and extract statistics."
    tools=[execute_python_code]
)

# إضافة خاصية التنقل (Handoffs): عميل البرمجة يمكنه تحويل المستخدم لعميل البيانات والعكس
def transfer_to_data_agent():
    return data_agent

def transfer_to_coding_agent():
    return coding_agent

coding_agent.tools.append(transfer_to_data_agent)
data_agent.tools.append(transfer_to_coding_agent)