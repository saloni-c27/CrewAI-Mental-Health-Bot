# src/mental_health_support_bot/crew.py
from __future__ import annotations
import json
import os
from typing import List, Type, Optional

from pydantic import BaseModel, Field
from crewai import Agent, Task, Crew, Process
from crewai.tools import BaseTool

# ---------- Custom Tool ----------
class SelfCareLookupInput(BaseModel):
    mood_label: str = Field(..., description="Normalized mood label, e.g. anxious, sad, stressed, angry, bored")
    limit: int = Field(3, description="How many items to return (1-5)")

class SelfCareLookupTool(BaseTool):
    name: str = "self_care_lookup"
    description: str = "Returns self-care suggestions for a given mood label from the local knowledge DB."
    args_schema: Type[BaseModel] = SelfCareLookupInput

    def _run(self, mood_label: str, limit: int = 3) -> str:
        root = os.path.dirname(os.path.abspath(__file__))
        db_path = os.path.join(root, "knowledge", "self_care_db.json")
        with open(db_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        mood = mood_label.lower().strip()
        ideas = data.get(mood, [])
        ideas = ideas[: max(1, min(limit, 5))]
        return json.dumps({"mood": mood, "suggestions": ideas}, ensure_ascii=False)

# ---------- Agents & Tasks via YAML ----------

from crewai.project import CrewBase, agent, task, crew

@CrewBase
class MentalHealthSupportCrew:
    """Mental Health Support Bot: Mood Analyzer -> Companion -> Self-Care Recommender"""

    # Load YAML config
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # Tools
    self_care_tool = SelfCareLookupTool()

    @agent
    def mood_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["mood_analyzer"],
            allow_delegation=False
        )

    @agent
    def companion(self) -> Agent:
        return Agent(
            config=self.agents_config["companion"],
            allow_delegation=False
        )

    @agent
    def recommender(self) -> Agent:
        return Agent(
            config=self.agents_config["self_care_recommender"],
            tools=[self_care_tool],
            allow_delegation=False
        )

    @task
    def analyze_mood(self) -> Task:
        return Task(config=self.tasks_config["analyze_mood"])

    @task
    def companion_reply(self) -> Task:
        return Task(config=self.tasks_config["companion_reply"])

    @task
    def recommend_self_care(self) -> Task:
        return Task(config=self.tasks_config["recommend_self_care"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=[self.mood_analyzer(), self.companion(), self.recommender()],
            tasks=[self.analyze_mood(), self.companion_reply(), self.recommend_self_care()],
            process=Process.sequential,
            memory=True,          
            verbose=True
        )
