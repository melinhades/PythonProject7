from langchain.agents import create_agent
from model.factory import chat_model
from utils.prompt_loader import load_system_prompts
from agent.tools.agent_tools import (rag_summarize,get_user_id,get_user_location,get_current_month,
                                     get_weather,fill_context_for_report,fetch_external_data)
from agent.tools.middleware import monitor_tool,log_before_model,report_prompt_switch

class ReactAgent():
    def __init__(self):
        self.system_prompt = load_system_prompts()
        self.agent=create_agent(
            model=chat_model,
            tools=[rag_summarize,get_user_id,get_user_location,get_current_month,
                   get_weather,fetch_external_data,fill_context_for_report],
            middleware=[monitor_tool,report_prompt_switch,log_before_model],
        )

    def execute_stream(self, query=None, history=None):
        messages = [{"role": "system", "content": self.system_prompt}]

        if history:
            for msg in history:
                if msg["role"] in ("user", "assistant"):
                    messages.append({"role": msg["role"], "content": msg["content"]})
        elif query:
            messages.append({"role": "user", "content": query})

        input_dict = {"messages": messages}
        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):
            latest_message = chunk["messages"][-1]
            if latest_message.content:
                yield latest_message.content.strip() + "\n"

if __name__ == '__main__':
    agent = ReactAgent()
    for chunk in agent.execute_stream(query="给我生成我的使用报告"):
        print(chunk, end="", flush=True)
