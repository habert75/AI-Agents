from typing import Any, List
from typing_extensions import TypedDict
from langgraph.graph import StateGraph
from visualizer import visualize
from langgraph.graph import START, END


# ---------------------------
# Define the graph
# ---------------------------

# State
class State(TypedDict):
    data: List[Any]

# Test node
def TestNode(name: str):
    def test_node(state: State):
        return {"data": [name]}
    return test_node

# Build the graph
builder = StateGraph(State)
builder.add_node("a", TestNode("A"))
builder.add_node("b", TestNode("B"))
builder.add_node("c", TestNode("C"))

# Add edges
builder.add_edge(START, "a")
builder.add_edge("a", "b")
builder.add_edge("b", "c")
builder.add_edge("c", END)

# or set entry and finish points
# builder.set_entry_point("a")
# builder.set_finish_point("a")

# Graph object
graph = builder.compile()

# Visualize the graph
visualize(graph, "graph1.png")


# ---------------------------
# Run the graph
# ---------------------------
initial_state = { "data": [] }
result = graph.invoke(initial_state)
print(result)