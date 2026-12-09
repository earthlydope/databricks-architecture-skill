# AI security on Databricks: what to show and what to check

AI adds assets and attack paths that a normal security view does not cover: models, prompts, knowledge indexes, the tools an agent can call, and decisions people take on a model's advice. This file covers generative AI, agents and machine learning on Databricks. **Databricks AI features change faster than anything else on the platform** (an "AI governance" product went GA in August 2026 and two agent products became legacy two months later): verify each feature with `scripts/dbx_lookup.py` before relying on it. Facts below carry the release-note date (read 9 December 2026).

## 1. Inventory first

| Asset | Examples | Record |
|---|---|---|
| Models | Databricks-hosted foundation models, external models, custom models on Model Serving, fine-tuned models | Name, version, provider, **region and Geo**, retirement date |
| Knowledge | Delta tables, volumes, AI Search indexes (formerly Vector Search), Genie Agent data sources | Classification, owner, who may read, refresh method |
| Instructions | Prompts, skills, Genie instructions | Version control, who can change |
| Agents and tools | Agents on Databricks Apps or Model Serving, MCP servers (managed MCP servers were Public Preview on 27 Jan 2026), functions, Genie Agents | Scope, identity, approval needed |
| Endpoints | Model Serving endpoints, Unity Gateway services | Network exposure, authentication, rate limits |
| Outputs | Answers, actions, written data | Who sees them, whether a person approves |

## 2. Threats to map

Both lists were read on https://genai.owasp.org on 9 December 2026.

**OWASP Top 10 for LLM Applications, 2026 edition:** LLM01 Prompt Injection; LLM02 Sensitive Information Disclosure; LLM03 Excessive Agency; LLM04 Supply Chain; LLM05 Data and Model Poisoning; LLM06 Unbounded Consumption; LLM07 Misinformation; LLM08 Hidden Context Exposure; LLM09 Vector and Embedding Weaknesses; LLM10 Improper Output Handling. (The 2025 edition used different numbers and names, for example "System Prompt Leakage".)

**OWASP Top 10 for Agentic Applications, 2026:** ASI01 Agent Goal Hijack; ASI02 Tool Misuse and Exploitation; ASI03 Identity and Privilege Abuse; ASI04 Agentic Supply Chain Vulnerabilities; ASI05 Unexpected Code Execution (RCE); ASI06 Memory and Context Poisoning; ASI07 Insecure Inter-Agent Communication; ASI08 Cascading Failures; ASI09 Human-Agent Trust Exploitation; ASI10 Rogue Agents.

**MITRE ATLAS** (https://atlas.mitre.org/) for adversary tactics against ML systems. Classical ML: evasion, poisoning, model inversion and theft, drift.

## 3. Databricks controls to show (each with its dated source)

| Layer | What Databricks documents |
|---|---|
| AI governance | **Unity Gateway** (GA 4 Aug 2026): control which AI services teams can use, route and manage AI traffic across providers, govern MCP servers for access and cost, monitor usage, cost, access and lineage; it is part of Unity Catalog. Some capabilities, including service policies and agent services, remain Beta. AI Functions usage counts toward Unity Gateway budgets (1 Nov 2026). Consumer access to query Unity Gateway services GA 15 Oct 2026 |
| Data access | Unity Catalog privileges and attribute-based access control (GA 28 Apr 2026) apply to the data an agent or Genie Agent reads; document-level or row-level rules belong in the catalogue, not the prompt. Data classification and data profiling help find sensitive data and quality problems |
| Identity | Service principals and OAuth for apps and agents; personal access token auto-scoping GA 7 Dec 2026; OAuth M2M for Unity Catalog JDBC connections GA 2 Dec 2026 |
| Agents | Agent Bricks is the umbrella for AI capabilities (27 Mar 2026). Knowledge Assistant and Supervisor Agent are **legacy** (12 Oct 2026): Databricks recommends the Agent Bricks CLI for code agents and Genie Agents for no-code. Genie Agents can be shared externally with OpenSharing (Beta, 17 Jun 2026) |
| Observability | MLflow tracing, with trace storage in Unity Catalog GA 16 Jul 2026; production monitoring; system tables for usage and audit; Unity Gateway monitoring |
| Platform AI features | "Partner-powered AI features can no longer be disabled in the settings UI" (8 Sep 2026): record where processing happens (Designated Services and Geos, `regions.md`) and whether cross-Geo processing is enabled |
| Security operations | Lakewatch (Beta since 9 Nov 2026) ingests security logs into governed tables and runs detections: mark it Beta |

## 4. What a reviewer expects on the page

- Trust boundaries around each model, agent and tool; which side holds secrets and data.
- For every tool an agent can call: its identity, what it can read and write, whether a person approves.
- The inference path with region and Geo named, and the data-residency statement.
- A **model lifecycle plan**: hosted models retire on a published schedule (several retired July to November 2026; Claude Sonnet 4.5 is scheduled for 15 Mar 2027): name the replacement policy.
- Evaluation and red-team evidence; monitoring for drift and abuse; a kill switch per agent.
- Which AI features are Beta or Public Preview, with fallbacks.

## 5. Questions that expose gaps

Which model version and region does each request use, and what happens when it is retired? What can the agent do if the prompt is hostile? Which rows can user A retrieve that user B must not see? What stops a loop from spending the month's budget in an hour? Who is told when a policy blocks something?
