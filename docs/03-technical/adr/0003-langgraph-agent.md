# ADR 0003: LangGraph for agent orchestration
**Status:** Accepted
**Context:** The assistant must route between document search, SQL, calculators, comparison and clarifying questions, keep session state, and be testable. LangChain/LangGraph appear frequently in AI engineering job postings.
**Decision:** Model the agent as a LangGraph state graph with explicit nodes and a Postgres checkpointer. Use LangChain only where it saves effort (loaders, integrations); keep retrieval code our own.
**Alternatives:** Hand-written tool loop with the provider SDK (simplest, less to learn); other agent frameworks (CrewAI, LlamaIndex agents, provider agent SDKs).
**Consequences:** Clear, inspectable control flow and resumable sessions. Some framework coupling; mitigated by keeping tools as plain Python functions reused by the MCP server.
