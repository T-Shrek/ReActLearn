# ReActPilot

ReActPilot is a ReAct-based personalized study planning agent built with Python and Groq.

The application uses the ReAct (Reasoning and Acting) approach to dynamically gather information about study topics, prerequisites, difficulty, and estimated study time before generating a personalized study plan.

## What is ReAct?

ReAct stands for:

**Reason + Act**

Instead of asking an LLM to directly generate an answer, the ReAct approach allows the model to interact with external tools.

The basic loop is:

```text
User Query
    ↓
LLM
    ↓
Action
    ↓
Tool
    ↓
Observation
    ↓
LLM
    ↓
Action
    ↓
Tool
    ↓
Observation
    ↓
Final Answer
