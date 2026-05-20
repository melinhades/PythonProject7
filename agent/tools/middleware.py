from typing import Callable

from langchain.agents import AgentState
from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest
from langchain_core.messages import ToolMessage
from langgraph.prebuilt.tool_node import ToolCallRequest
from langgraph.runtime import Runtime
from langgraph.types import Command

from agent.tools.agent_tools import fill_context_for_report
from utils.logger_handler import logger
from utils.prompt_loader import load_report_prompts, load_system_prompts


@wrap_tool_call
def monitor_tool(
        request:ToolCallRequest, #请求的数据封装
        handler:Callable[[ToolCallRequest], ToolMessage | Command] #执行的函数本身
) ->ToolMessage | Command:#工具执行的监控
    logger.info(f"[tool monitor]执行工具:{request.tool_call['name']}")
    logger.info(f"[tool monitor]执行工具:{request.tool_call['name']}")
    try:
        result=handler(request)
        logger.info(f"[tool monitor]工具{request.tool_call['name']}调用成功")

        if request.tool_call['name'] == "fill_context_for_report":
            request.runtime.context["report"] = True
        return result
    except Exception as e:
        logger.error(f"工具{request.tool_call['name']}调用失败，原因：{str(e)}")
        raise e

@before_model
def log_before_model(
        state:AgentState, #整个Agent智能体中的状态记录
        runtime:Runtime, #记录了整个执行过程中的上下文信息
):#在模型执行前输出日志
    logger.info(f"[log_before_model]即将调用模型，带有{len(state['messages'])}条消息。")
    logger.debug(f"[log_before_model]{type(state['messages'][-1]).__name__} | {state['messages'][-1].content.strip()}")
@dynamic_prompt #每一次在生成提示词前,调用此函数
def report_prompt_switch(request: ModelRequest): #动态切换提示词
    is_report=request.runtime.context.get("report",False)
    if is_report:               #是报告生成场景，返回报告生成提示词内容
        return load_report_prompts()

    return load_system_prompts()
