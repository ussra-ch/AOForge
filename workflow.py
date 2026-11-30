from typing import TypedDict, Any

from langgraph.graph import END, START, StateGraph
from analyzer import extract_requirements, analyze_tender
from retrieval import search_chunks_hybrid, split_into_chunks, rerank_chunks
import json
from agent import Agent
from prompts import PLANNER_PROMPT

class PlanStep(TypedDict):
    action: str
    requirement: str


class WorkflowState(TypedDict):
    tender_text: str
    company_text: str
    plan: list[PlanStep]
    evidence: list 
    report: str
    embedding_model: Any
    company_filename: str
    reranker: Any


def planner(state: WorkflowState):
    agent = Agent(system_prompt=PLANNER_PROMPT)
    response = agent.run(state["tender_text"])

    try:
        plan = json.loads(response)
    except json.JSONDecodeError as error:
        raise ValueError(
            "Le modèle n'a pas renvoyé un plan JSON valide."
        ) from error

    allowed_actions = {"search_company_documents", "record_tender_info"}

    if not isinstance(plan, list) or not plan:
        raise ValueError("Le plan doit être une liste non vide.")

    for step in plan:
        if (
            not isinstance(step, dict)
            or step.get("action") not in allowed_actions
            or not isinstance(step.get("requirement"), str)
            or not step["requirement"].strip()
        ):
            raise ValueError("Le plan contient une étape invalide.")

    return {"plan": plan}


def executor(state: WorkflowState):
    chunks = split_into_chunks(state["company_text"])
    evidence = []

    for step in state["plan"]:
        action = step["action"]
        requirement = step["requirement"]

        if action == "search_company_documents":
            matches = search_chunks_hybrid(
                requirement,
                chunks,
                state["embedding_model"],
            )
            matches = rerank_chunks(
                requirement,
                matches,
                state["reranker"],
            )

        elif action == "record_tender_info":
            matches = []

        else:
            raise ValueError(f"Action inconnue : {action}")

        evidence.append({
            "action": action,
            "requirement": requirement,
            "matches": matches,
        })

    return {"evidence": evidence}


def generate_report(state: WorkflowState):
        evidence_sections = []
        for item in state["evidence"]:
                if item["action"] == "record_tender_info":
                    evidence_sections.append(
                        f"Information issue de l'appel d'offres : "
                        f"{item['requirement']}"
                    )
                    continue

                matches = item["matches"]

                if matches:
                    excerpts = "\n".join(f"- {match}" for match in matches)
                else:
                    excerpts = "Aucun extrait trouvé."

                evidence_sections.append(
                    f"Exigence : {item['requirement']}\n"
                    f"Extraits trouvés :\n{excerpts}"
                )

        evidence_text = "\n\n".join(evidence_sections)

        report = analyze_tender(
            state["tender_text"],
            evidence_text,
            state["company_filename"],
        )

        return {"report": report}


def build_workflow():
        graph = StateGraph(WorkflowState)
        graph.add_node("planner", planner)
        graph.add_node("executor", executor)
        graph.add_node("report", generate_report)

        graph.add_edge(START, "planner")
        graph.add_edge("planner", "executor")
        graph.add_edge("executor", "report")
        graph.add_edge("report", END)

        return graph.compile()