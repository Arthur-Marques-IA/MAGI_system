# main.py
import asyncio
from engine.decision_engine import run_magi


def print_resultado(decision):
    print("\n" + "="*60)
    print(f"  VEREDITO MAGI: {decision.veredito}  ({decision.placar})")
    print("="*60)

    print("\n[VOTOS INICIAIS]")
    for v in decision.votos:
        simbolo = "✓" if v.voto else "✗"
        print(f"  {simbolo} {v.agent_name}: {v.argumento}")

    if decision.votos_debate:
        print("\n[VOTOS APÓS DEBATE]")
        for v in decision.votos_debate:
            simbolo = "✓" if v.voto else "✗"
            print(f"  {simbolo} {v.agent_name}: {v.argumento}")

    if decision.sintese:
        print("\n[SÍNTESE EXECUTIVA]")
        s = decision.sintese
        print(f"  Argumento decisivo : {s.get('argumento_decisivo', '')}")
        print(f"  Riscos em aberto   : {s.get('riscos_em_aberto', '')}")
        print(f"  Resumo             : {s.get('resumo', '')}")
    print()


async def main():
    proposta = (input("\nDigite a proposta para análise: "))
    print(f"\nProposta submetida ao MAGI:\n  {proposta}\n")
    decision = await run_magi(proposta)
    print_resultado(decision)


if __name__ == "__main__":
    asyncio.run(main())