# agents/orchestrator.py

from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from agents.pattern_matcher import pattern_matcher_agent
from agents.troubleshooter import troubleshooter_agent
from utils.slack_notify import send_slack_alert

# State define karo — agents ke beech data yahan flow karta hai
class AgentState(TypedDict):
    sensor_data: dict
    pattern_result: Optional[dict]
    troubleshoot_result: Optional[dict]
    final_status: Optional[str]

# Node 1: Pattern Matching
def run_pattern_matcher(state: AgentState) -> AgentState:
    print("🔍 Agent 1: Analyzing sensor pattern...")
    result = pattern_matcher_agent(state["sensor_data"])
    state["pattern_result"] = result
    return state

# Node 2: Should we troubleshoot?
def should_troubleshoot(state: AgentState) -> str:
    if state["pattern_result"]["is_anomaly"]:
        print(f"⚠️  Anomaly detected! Severity: {state['pattern_result']['severity']}")
        return "troubleshoot"
    else:
        print("✅ Reading normal — no action needed")
        return "end"

# Node 3: Troubleshooting
def run_troubleshooter(state: AgentState) -> AgentState:
    print("🔧 Agent 2: Searching manual and creating work order...")
    result = troubleshooter_agent(state["pattern_result"])
    state["troubleshoot_result"] = result
    return state

# Node 4: Slack Notification
def send_notification(state: AgentState) -> AgentState:
    print("📨 Sending Slack alert...")
    send_slack_alert(state["pattern_result"], state["troubleshoot_result"])
    state["final_status"] = "alert_sent"
    return state

# Graph banao
def build_agent_graph():
    graph = StateGraph(AgentState)

    # Nodes add karo
    graph.add_node("pattern_matcher", run_pattern_matcher)
    graph.add_node("troubleshooter", run_troubleshooter)
    graph.add_node("notifier", send_notification)

    # Entry point
    graph.set_entry_point("pattern_matcher")

    # Conditional routing
    graph.add_conditional_edges(
        "pattern_matcher",
        should_troubleshoot,
        {
            "troubleshoot": "troubleshooter",
            "end": END
        }
    )

    # Linear flow: troubleshoot → notify → end
    graph.add_edge("troubleshooter", "notifier")
    graph.add_edge("notifier", END)

    return graph.compile()

# Global graph instance
agent_graph = build_agent_graph()

def process_sensor_reading(sensor_data: dict) -> dict:
    """Main entry point — sensor data do, agent graph chalao"""
    initial_state = AgentState(
        sensor_data=sensor_data,
        pattern_result=None,
        troubleshoot_result=None,
        final_status=None
    )
    final_state = agent_graph.invoke(initial_state)
    return final_state