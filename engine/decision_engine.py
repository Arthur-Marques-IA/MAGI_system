# engine/decision_engine.py
import asyncio
import json
import re
from dataclasses import dataclass
from typing import Optional

from google.adk.agents import LlmAgent
from google.adk.runners import InMemoryRunner
from google.genai.types import Content, Part

from agents.melchior import melchior_agent
from agents.balthasar import balthasar_agent
from agents.casper import casper_agent
from agents.synthesizer import synthesizer_agent


@dataclass
class VoteResult:
    agent_name: str
    voto: int
    argumento: str


@dataclass
class MAGIDecision:
    veredito: str
    placar: str
    foi_unanime: bool
    votos: list[VoteResult]
    votos_debate: Optional[list[VoteResult]]
    sintese: Optional[dict]


def _parse_vote(text: str, agent_name: str) -> VoteResult:
    clean = re.sub(r"```json|```|json", "", text, flags=re.IGNORECASE).strip()
    try:
        start = clean.find('{')
        end = clean.rfind('}') + 1
        if start != -1 and end != 0:
            clean = clean[start:end]
        data = json.loads(clean)
        return VoteResult(
            agent_name=agent_name,
            voto=int(data.get("voto", 0)),
            argumento=data.get("argumento", "Sem justificativa."),
        )
    except (json.JSONDecodeError, KeyError, ValueError) as e:
        return VoteResult(
            agent_name=agent_name,
            voto=0,
            argumento=f"[Erro de parse: {e}] Output: {text[:100]}",
        )


async def _call_agent(agent: LlmAgent, prompt: str) -> str:
    app_name = f"magi_{agent.name}"
    runner = InMemoryRunner(agent=agent, app_name=app_name)
    
    session = await runner.session_service.create_session(
        app_name=app_name,
        user_id="magi_system",
    )

    content = Content(role="user", parts=[Part(text=prompt)])
    final_text = ""

    async for event in runner.run_async(
        user_id="magi_system",
        session_id=session.id,
        new_message=content,
    ):
        if event.is_final_response() and event.content:
            for part in event.content.parts:
                text_part = getattr(part, "text", None)
                if text_part:
                    final_text += text_part

    return final_text


async def _vote_blind(proposal: str) -> list[VoteResult]:
    results = await asyncio.gather(
        _call_agent(melchior_agent, proposal),
        _call_agent(balthasar_agent, proposal),
        _call_agent(casper_agent, proposal),
    )
    agents = [melchior_agent, balthasar_agent, casper_agent]
    return [_parse_vote(text, a.name) for text, a in zip(results, agents)]


def _build_debate_prompt(proposal: str, votos: list[VoteResult]) -> str:
    logs = "\n".join(
        f"- {v.agent_name} votou {'APROVAR' if v.voto else 'REPROVAR'}: {v.argumento}"
        for v in votos
    )
    return f"""Proposta original:
{proposal}

---
Votos iniciais dos seus colegas:
{logs}

Reavalie sua posição. Mude seu voto SOMENTE se um argumento dos colegas refutou
concretamente o seu. Responda no mesmo formato JSON:
{{
  "voto": 0,
  "argumento": "Sua posição final em 2-4 frases."
}}"""


async def _vote_debate(proposal: str, votos_iniciais: list[VoteResult]) -> list[VoteResult]:
    debate_prompt = _build_debate_prompt(proposal, votos_iniciais)
    results = await asyncio.gather(
        _call_agent(melchior_agent, debate_prompt),
        _call_agent(balthasar_agent, debate_prompt),
        _call_agent(casper_agent, debate_prompt),
    )
    agents = [melchior_agent, balthasar_agent, casper_agent]
    return [_parse_vote(text, a.name) for text, a in zip(results, agents)]


async def _synthesize(proposal: str, all_votes: list[VoteResult], veredito: str) -> dict:
    logs = "\n".join(
        f"- {v.agent_name} votou {'APROVAR' if v.voto else 'REPROVAR'}: {v.argumento}"
        for v in all_votes
    )
    prompt = f"""Proposta: {proposal}

Logs do debate:
{logs}

Veredito final: {veredito}

Produza a síntese executiva."""
    text = await _call_agent(synthesizer_agent, prompt)
    clean = re.sub(r"```json|```", "", text).strip()
    try:
        start = clean.find('{')
        end = clean.rfind('}') + 1
        if start != -1 and end != 0:
            clean = clean[start:end]
        return json.loads(clean)
    except json.JSONDecodeError:
        return {"resumo": text, "argumento_decisivo": "", "riscos_em_aberto": ""}


async def run_magi(proposal: str) -> MAGIDecision:
    # Camada A: voto cego simultâneo
    votos_iniciais = await _vote_blind(proposal)
    soma = sum(v.voto for v in votos_iniciais)

    # Curto-circuito: unanimidade
    if soma == 3:
        sintese = await _synthesize(proposal, votos_iniciais, "APROVADO")
        return MAGIDecision(
            veredito="APROVADO", placar="3/3", foi_unanime=True,
            votos=votos_iniciais, votos_debate=None, sintese=sintese,
        )
    if soma == 0:
        sintese = await _synthesize(proposal, votos_iniciais, "REPROVADO")
        return MAGIDecision(
            veredito="REPROVADO", placar="0/3", foi_unanime=True,
            votos=votos_iniciais, votos_debate=None, sintese=sintese,
        )

    # Camada B: debate único com re-voto
    votos_finais = await _vote_debate(proposal, votos_iniciais)
    soma_final = sum(v.voto for v in votos_finais)
    veredito = "APROVADO" if soma_final >= 2 else "REPROVADO"
    placar = f"{soma_final}/3"

    todos_votos = votos_iniciais + votos_finais
    sintese = await _synthesize(proposal, todos_votos, veredito)

    return MAGIDecision(
        veredito=veredito, placar=placar, foi_unanime=False,
        votos=votos_iniciais, votos_debate=votos_finais, sintese=sintese,
    )