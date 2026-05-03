# 🧠 MAGI: Multi-Agent Decision Engine

[](https://www.python.org/)
[](https://www.google.com/search?q=https://github.com/google/adk)
[](https://deepmind.google/technologies/gemini/)

Este projeto é uma implementação funcional do sistema de supercomputadores **MAGI**, inspirado no universo de *Neon Genesis Evangelion*. Ele utiliza o **Google Agent Development Kit (ADK)** para orquestrar um comitê de decisão composto por três agentes com epistemologias conflitantes, garantindo que propostas sejam analisadas sob óticas de lógica pura, risco catastrófico e custo de oportunidade.

## 🏛️ Arquitetura do Sistema

O MAGI não é apenas um chatbot; é um processo deliberativo. Ele divide a consciência da decisão em três pilares fundamentais:

1.  **Melchior (O Cientista):** Foca na validade das premissas e na coerência lógica. Se os dados não batem, o voto é 0.
2.  **Balthasar (O Cético):** Atua na gestão de riscos e cenários de falha. Sua prioridade é evitar o erro irreversível.
3.  **Casper (A Pragmática):** Avalia o custo da inação e o que se perde ao manter o *status quo*.
4.  **Synthesizer (O Auditor):** Um agente observador que extrai o "argumento decisivo" e os riscos que permanecem após o debate.

## 🛠️ Tecnologias Utilizadas

  * **Google ADK:** Para definição e orquestração dos agentes.
  * **Gemini 2.0 Flash:** O motor de inferência de baixa latência e alta capacidade lógica.
  * **Python / Asyncio:** Para execução assíncrona do debate entre os agentes.

## 🚀 Como Executar

1.  **Clone o repositório:**

    ```bash
    git clone https://github.com/Arthur-Marques-IA/MAGI_system
    cd MAGI_system
    ```

2.  **Configure as variáveis de ambiente:**
    Edite o arquivo `.env example` adicionando sua chave de API:

    ```env
    GOOGLE_API_KEY=sua_chave_aqui
    ```

3.  **Instale as dependências:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Inicie o sistema:**

    ```bash
    python main.py
    ```

## 📊 Fluxo de Decisão

O `main.py` inicia um loop onde os agentes primeiro votam de forma independente. Em seguida, eles entram em uma fase de debate onde lêem os argumentos uns dos outros, podendo alterar seu voto caso sejam convencidos logicamente (Melchior), por mitigação de risco (Balthasar) ou por custo de oportunidade (Casper).

-----

### 🧠 Por que este projeto?

Este repositório faz parte dos meus estudos sobre **Orquestração de Agentes**. O objetivo foi testar como diferentes "temperaturas" epistemológicas podem reduzir a alucinação e aumentar a segurança em processos de tomada de decisão corporativa.

-----

**Nota Técnica:** Este sistema foi desenvolvido como parte de um estudo prático de implementação de MAS (Multi-Agent Systems).