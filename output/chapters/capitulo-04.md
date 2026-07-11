# Capítulo 4. Swarm: Ruflo, LangGraph e coordenação de times de agentes

No capítulo anterior, você configurou agentes OpenClaw isolados, cada um com seu binding fixo — como ter vários especialistas sentados em salas separadas, cada um atendendo uma linha telefônica específica. Funciona bem para atendimento direto. Mas e quando um usuário faz uma pergunta que exige pesquisa na web, redação técnica, revisão e formatação? Você não quer um agente fazendo tudo sozinho (e provavelmente fazendo mal). Você quer um *time* de agentes coordenados.

É aí que entram os **swarms**.

## O que é um swarm?

Um swarm é um time de agentes de IA que trabalham juntos em uma tarefa, com coordenação explícita. Diferente dos agentes OpenClaw, que são isolados e independentes, os agentes em um swarm compartilham contexto, dividem tarefas e se comunicam.

Pense na diferença:

| OpenClaw puro | Swarm orquestrado |
|---|---|
| Agente único por binding | Múltiplos agentes cooperando |
| Resposta direta ao usuário | Tarefa decomposta em subtarefas |
| Sem coordenação entre agentes | Coordenação explícita (coordenador) |
| Ideal para perguntas simples | Ideal para tarefas complexas |

## Ruflo: o meta-harness de agentes

**Ruflo** (anteriormente Claude Flow) é um framework que gerencia swarms, memória vetorial, servidores MCP e plugins. Você o usa como orquestrador interno — o cérebro que coordena o time de agentes.

Instalação é simples:

```bash
npx ruflo@latest init
```

Isso cria a estrutura de projeto no diretório atual. Depois, para iniciar um swarm:

```bash
npx ruflo@latest swarm init --config swarm-config.yaml
```

## Topologias de swarm

Ruflo suporta três topologias principais. Cada uma resolve um problema diferente.

### Hierarchical (queen/workers)

A topologia mais comum e a que você vai usar 90% do tempo. Um agente **coordenador** (queen) recebe a tarefa, decompõe em subtarefas, distribui para **workers** especializados, coleta resultados e monta a resposta final.

```
Usuário → Queen → [Worker A, Worker B, Worker C] → Queen → Resposta
```

**Quando usar**: tarefas que podem ser decompostas em etapas independentes — escrita, pesquisa multi-fonte, análise de dados, geração de relatórios.

### Mesh (comunicação livre)

Todos os agentes podem se comunicar diretamente entre si. Não há coordenador central. Cada agente decide com quem falar e quando.

```
Worker A ↔ Worker B ↔ Worker C
  ↕         ↕         ↕
Worker D ↔ Worker E
```

**Quando usar**: simulações, jogos de tabuleiro com múltiplos jogadores IA, sistemas onde a dinâmica de grupo é mais importante que a coordenação centralizada.

**Cuidado**: comunicação livre pode gerar loops infinitos ou custos imprevisíveis. Sempre defina limites de iterações.

### Adaptive (dinâmica)

A topologia muda durante a execução. O swarm pode começar hierarchical, detectar que precisa de um novo worker especializado e spawná-lo dinamicamente.

**Quando usar**: sistemas que precisam se adaptar a tarefas imprevistas, onde você não sabe de antemão quantos ou quais workers serão necessários.

## Foco em hierarchical: o padrão queen/workers

Vamos nos aprofundar na topologia hierarchical, que é a mais útil para produção.

### O papel da queen

A queen não faz o trabalho pesado — ela **coordena**. Suas responsabilidades:

1. **Analisar a tarefa**: entender o que o usuário precisa
2. **Decompor**: quebrar em subtarefas atômicas
3. **Delegar**: enviar cada subtarefa ao worker especializado
4. **Agregar**: coletar resultados parciais
5. **Validar**: verificar consistência e qualidade
6. **Montar**: produzir a resposta final coesa

### O papel dos workers

Cada worker é especialista em uma área. Eles não sabem o quadro completo — só executam a tarefa que recebem e devolvem o resultado.

### Exemplo prático: swarm de escrita

Crie um arquivo `swarm-config.yaml`:

```yaml
swarm:
  name: writing-swarm
  topology: hierarchical
  max_iterations: 10
  timeout: 120

coordinator:
  model: gpt-4o
  system_prompt: >
    Você coordena um time de escrita. 
    Ao receber uma solicitação, decomponha em:
    1. Pesquisa (enviar ao researcher)
    2. Redação (enviar ao writer)
    3. Revisão (enviar ao editor)
    
    Só entregue o resultado final após todas as etapas.
    Se houver inconsistências, peça revisão adicional.

workers:
  - name: researcher
    model: claude-3-haiku
    system_prompt: >
      Você é um pesquisador. Busque informações relevantes
      sobre o tópico solicitado. Retorne fatos, fontes e dados.
    tools:
      - web_search
      - database

  - name: writer
    model: gpt-4o-mini
    system_prompt: >
      Você é um redator. Use as informações do pesquisador
      para produzir um texto claro e bem estruturado.
    tools:
      - text_editor

  - name: editor
    model: claude-3-sonnet
    system_prompt: >
      Você é um editor. Revise o texto para gramática, estilo
      e coesão. Aplique o guia de estilo da empresa.
    tools:
      - grammar_check
      - style_guide

memory:
  type: vector
  store: local
  path: ./memory_store
  embedding_model: text-embedding-3-small

mcp:
  enabled: true
  tools:
    - name: web_search
      endpoint: http://localhost:3001/mcp
    - name: database
      endpoint: http://localhost:3001/mcp
    - name: text_editor
      endpoint: http://localhost:3002/mcp
```

Inicie o swarm:

```bash
npx ruflo@latest swarm init --config swarm-config.yaml
```

## Quando usar OpenClaw puro vs. swarm?

Essa é a decisão arquitetural mais importante. A regra é simples:

**Use OpenClaw puro quando:**
- O usuário faz perguntas diretas que um agente consegue responder sozinho
- A tarefa é reativa (pergunta → resposta)
- Você precisa de latência baixa (respostas em segundos)
- O custo por chamada precisa ser mínimo

**Use swarm quando:**
- A tarefa exige múltiplas habilidades (pesquisar + escrever + revisar)
- A resposta precisa ser elaborada (artigos, relatórios, análises)
- Você quer qualidade consistente com revisão automática
- Pode tolerar latência maior (30 segundos a 2 minutos)

## Combinando OpenClaw + Ruflo: o padrão híbrido

A mágica acontece quando você junta os dois. O OpenClaw vira o **gateway de canais** (a portaria do prédio), e o Ruflo vira o **orquestrador interno** (o gerente que coordena os times).

### Fluxo completo

```
1. Usuário envia mensagem no WhatsApp
2. OpenClaw recebe, roteia para agente "deep-work"
3. Agente OpenClaw detecta que é tarefa complexa
4. Agente invoca swarm Ruflo via API interna
5. Queen decompõe, workers executam
6. Swarm retorna resultado para agente OpenClaw
7. Agente OpenClaw formata e responde no WhatsApp
```

### Implementação prática

No agente OpenClaw, você configura uma skill que chama o swarm:

```bash
# Configurar agente com skill de swarm
openclaw agents config deep-work --skills "conversation,swarm_orchestrator"
```

O agente OpenClaw, ao receber uma pergunta complexa, faz uma chamada HTTP para o Ruflo:

```
POST /swarm/execute
Content-Type: application/json

{
  "task": "Escreva um artigo de 1000 palavras sobre IA agentica",
  "context": {
    "user_id": "whatsapp_123",
    "tone": "profissional",
    "language": "pt-BR"
  },
  "swarm_config": "writing-swarm"
}
```

Resposta do Ruflo:

```json
{
  "task_id": "swarm_001",
  "status": "completed",
  "result": "Artigo completo em markdown...",
  "metrics": {
    "tokens_used": 4500,
    "agents_involved": ["queen", "researcher", "writer", "editor"],
    "execution_time": "45s"
  }
}
```

### Para tarefas longas (mais de 30 segundos)

Use o padrão assíncrono com webhook:

```bash
# OpenClaw envia tarefa e recebe task_id imediato
POST /swarm/execute_async

# Ruflo processa e quando termina, chama o webhook do OpenClaw
POST /webhook/swarm-complete
{
  "task_id": "swarm_001",
  "result": "..."
}

# OpenClaw então envia a resposta ao usuário no canal original
```

## LangGraph: a alternativa para fluxos complexos

Enquanto Ruflo é ótimo para swarms prontos, **LangGraph** (da LangChain) é mais indicado quando você precisa de controle granular sobre o fluxo entre agentes — como um grafo direcionado com ciclos, condições e estados compartilhados.

Use LangGraph quando:
- O fluxo tem decisões condicionais complexas
- Você precisa de loops (ex: refinar até passar em testes)
- O estado compartilhado entre agentes é crítico

Para a maioria dos casos, Ruflo é mais simples e suficiente. LangGraph é para quando Ruflo não dá conta.

## Segurança em swarms

Swarms introduzem novos riscos de segurança:

1. **Comunicação entre agentes**: um worker mal configurado pode vazar contexto para outro. No Ruflo, a comunicação hierarchical (só queen fala com workers) minimiza isso.

2. **Loop infinito**: sempre defina `max_iterations` no config do swarm.

3. **Custo descontrolado**: monitore tokens por execução. No exemplo acima, 4500 tokens para um artigo é razoável.

4. **Injeção de prompt**: um worker pode receber input malicioso de outro. Use sandbox por worker quando possível.

## Checklist do Arquiteto

- [ ] Decidi quando usar OpenClaw puro (tarefas simples) vs. swarm (tarefas complexas)
- [ ] Escolhi a topologia: hierarchical para 90% dos casos
- [ ] Defini papéis claros: queen coordena, workers executam
- [ ] Criei `swarm-config.yaml` com coordenador e workers
- [ ] Iniciei o swarm: `npx ruflo@latest swarm init --config swarm-config.yaml`
- [ ] Configurei o agente OpenClaw para invocar o swarm via API
- [ ] Implementei webhook para tarefas assíncronas (se necessário)
- [ ] Defini `max_iterations` e timeout no config do swarm
- [ ] Testei o fluxo completo: canal → OpenClaw → Ruflo → resposta
- [ ] Monitorei logs: `openclaw logs --tail 50` + logs do Ruflo

No próximo capítulo, vamos conectar tudo isso com memória persistente e ferramentas externas via MCP — para que seus agentes não apenas conversem, mas *façam coisas* no mundo real.