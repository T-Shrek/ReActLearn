import os
import re
from time import sleep
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY not found")

client=Groq(api_key=my_api_key)
model="qwen/qwen3.6-27b"

topics={
    "python basics": {"difficulty": "Easy", "hours": 5},
    "oop": {"difficulty": "Hard", "hours": 10},
    "decorators": {"difficulty": "Hard", "hours": 6},
    "file handling": {"difficulty": "Medium", "hours": 5},
    "exception handling": {"difficulty": "Medium", "hours": 4},
    "functions": {"difficulty": "Medium", "hours": 5},
    "modules": {"difficulty": "Easy", "hours": 3}
}

prerequisites={
    "oop": "Python basics and functions",
    "decorators": "Functions and Python basics",
    "file handling": "Python basics",
    "exception handling": "Python basics",
    "functions": "Python basics",
    "modules": "Python basics"
}

resources={
    "oop": [
        "Classes and Objects",
        "Inheritance",
        "Polymorphism",
        "Encapsulation"
    ],
    "decorators": [
        "Functions",
        "Higher-order functions",
        "Closures",
        "Decorator syntax"
    ],
    "python basics": [
        "Variables",
        "Data Types",
        "Operators",
        "Conditional Statements",
        "Loops"
    ],
    "functions": [
        "Function definition",
        "Arguments",
        "Return values",
        "Lambda functions"
    ],
    "file handling": [
        "Reading files",
        "Writing files",
        "File modes",
        "with statement"
    ],
    "exception handling": [
        "try and except",
        "else and finally",
        "Custom exceptions"
    ]
}

def get_topic_difficulty(topic):
    topic=topic.lower().strip()
    data=topics.get(topic)
    if not data:
        return "Topic not found"
    return data["difficulty"]

def get_topic_hours(topic):
    topic=topic.lower().strip()
    data=topics.get(topic)
    if not data:
        return "Topic not found"
    return data["hours"]

def get_topic_prerequisites(topic):
    topic=topic.lower().strip()
    return prerequisites.get(topic, "No prerequisites found")

def get_study_resources(topic):
    topic=topic.lower().strip()
    return resources.get(topic, ["No resources found"])

def calculator(expression):
    try:
        return eval(expression)
    except:
        return "Calculation Error"

tools={
    "get_topic_difficulty": get_topic_difficulty,
    "get_topic_hours": get_topic_hours,
    "get_topic_prerequisites": get_topic_prerequisites,
    "get_study_resources": get_study_resources,
    "calculator": calculator
}

system_prompt="""
You are StudyPilot, a ReAct-based academic planning agent.
Stick toh the rules and don't deviate.
Your job is to create a personalized study plan.

Available tools:

get_topic_difficulty(topic)
get_topic_hours(topic)
get_topic_prerequisites(topic)
get_study_resources(topic)
calculator(expression)

Rules:
1. Understand the student's available study time and weak topics.
2. For each weak topic, check:
   - difficulty
   - required study hours
   - prerequisites
3. Do not investigate unnecessary topics.
4. Do not check the same information twice.
5. Use calculator when you need to calculate total available study time or remaining study time.
6. Call only ONE tool at a time.
7. After calling a tool, STOP and wait for the Observation.
8. Never invent tool results.
9. Do not use <think> tags.
10. Do not expose hidden reasoning.
11. Use exactly this format for tools:
Action: tool_name("argument")
12. Once you know:
   - available study time
   - difficulty of weak topics
   - required hours of weak topics
   - prerequisites of weak topics
STOP using tools and create the study plan.
13. You do NOT need to investigate every prerequisite.
14. You do NOT need to investigate every topic in the database.
15. The final answer must use:
Final Answer:
Study Plan:
Day 1: ...
Day 2: ...
Day 3: ...
Total Study Time: ...
Priority Topics: ...
Revision Strategy: ...
16. The plan must fit within the student's available study time.
17. Give more time to difficult topics.
18. Study prerequisites before dependent topics.
19. Reserve some time for revision and practice.
"""

def clean_response(text):
    text=re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text=re.sub(r"<think>.*$", "", text, flags=re.DOTALL | re.IGNORECASE)
    return text.strip()

def parse_action(answer):
    pattern=r'Action\s*:\s*(\w+)\s*\(\s*"([^"]*)"\s*\)'
    match=re.search(pattern, answer, re.IGNORECASE)
    if not match:
        return None
    return match.group(1), match.group(2)

def run_agent(question):
    messages=[
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": question
        }
    ]
    for step in range(12):
        print("--STEP", step + 1)
        try:
            response=client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0,
                tool_choice="none"
            )
        except Exception as e:
            print("API ERROR:", e)
            break
        answer=response.choices[0].message.content or ""
        answer=clean_response(answer)
        print(answer)
        if re.search(r"Final Answer\s*:", answer, re.IGNORECASE):
            break
        action=parse_action(answer)
        if not action:
            print("ERROR: No valid Action found.")
            break
        tool_name, tool_input=action
        if tool_name not in tools:
            observation="Tool not found"
        else:
            try:
                observation=tools[tool_name](tool_input)
            except Exception as e:
                observation=f"Tool Error: {e}"
        print("Observation:", observation)
        messages.append({
            "role": "assistant",
            "content": answer
        })
        messages.append({
            "role": "user",
            "content": "Observation: " + str(observation)
        })
        sleep(1)

prompt="""
I have 15 days before my Python exam.
I can study 3 hours every day.
My weak topics are OOP and decorators.

Create a personalized study plan that prioritizes my weak topics,
covers their important prerequisites, includes practice and revision,
and stays within my available study time.
"""
run_agent(prompt)
