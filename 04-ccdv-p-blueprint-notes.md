# CCDV-P blueprint notes (exam guide v1.0)

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/01-full-study-notes|Foundations notes (M2–M5)]]

These notes follow the official **CCDV-P exam guide, version 1.0, effective November 2026**. The exam assumes that you know the CCDV-F content.

- Official guide: [CCDV-P exam guide (PDF)](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794947325/Claude_Certified_Developer-Professional_Exam_Guide.pdf)
- Official prep page: [Developer Professional prep courses](https://anthropic-partners.skilljar.com/path/claude-certified-developer-professional)
- Read on 2026-12-27.

**How to read these notes.** The guide gives the skills but few product details. Thus, each domain has two parts:
- **The guide says:** the skills that the exam measures.
- **Facts:** details from the official documentation and articles. The guide does not promise that these details are in the exam. Beta headers and limits can change.

## Exam facts

| Item | Value |
|---|---|
| Questions | 70: 60 scored and 10 unscored. You cannot see which are unscored |
| Type | Multiple choice and multiple response. Each item tells you how many to select |
| Time | 120 minutes (approximately 1 min 40 s for each question) |
| Pass score | 720 on a scale of 100–1,000 |
| Fee and validity | $175, valid for 12 months |
| Prerequisite | None. CCDV-F is recommended |
| Retake wait | 14 days, then 30 days, then 90 days. Maximum 4 attempts in 12 months |

| Domain | Weight | Questions in mock 1 |
|---|:-:|:-:|
| D1 Advanced Agent Architecture and Orchestration | 17% | 12 |
| D2 Production Integration, Reliability, and Knowledge Grounding | 20% | 14 |
| D3 Observability and Production Monitoring | 12% | 8 |
| D4 Advanced Debugging and Incident Response | 10% | 7 |
| D5 Evaluation Engineering and Quality Assurance | 12% | 8 |
| D6 Cost and Latency Optimization at Scale | 8% | 6 |
| D7 Runtime Guardrails and Production Security | 11% | 8 |
| D8 Agent Fleet Operations for Software Delivery | 10% | 7 |

## Six rules that answer many questions

1. **Find the failure class first.** Different stop conditions need different actions. One retry path for all of them is wrong.
2. **Measure before you change.** Use traces, segments and evals. Do not select a fix from one example.
3. **Mitigate first, then find the root cause.** In an incident, roll back or fail over first.
4. **A control must work when the model is wrong.** Use an allowlist, a scope or an approval. A prompt is not a boundary.
5. **An uncalibrated judge has no gate authority.** Compare it with human labels first.
6. **Change one thing at a time, on a small part of the traffic, with a rollback.**

---

## D1 Advanced Agent Architecture and Orchestration (17%)

**The guide says**
- Evaluate orchestration patterns: supervisor and workers, parallel subagents, isolation, communication, human approval.
- Keep long-running agents alive through an interruption, a restart or a model change.
- Use production data to decide between a workflow and an agent.
- Select a context policy: compaction, context editing, memory, cache-safe changes, and tool search.

**Facts: multi-agent**
- Good for: broad work with independent parts, and work that is larger than one context window. Bad for: tightly coupled work, for example most coding tasks.
- In Anthropic's data, agents use approximately 4× the tokens of a chat, and multi-agent systems approximately 15×. The value of the task must pay for this.
- Give each subagent an objective, an output format, the tools and sources, and clear limits. Without these, subagents do the same work two times or leave gaps.
- Tell the lead agent how many subagents to use for simple and for complex work. An early system started 50 subagents for simple queries.
- Large outputs: a subagent writes to a file system and returns a reference. This prevents loss of detail at each handoff.

**Facts: durable execution**
- An agent has state, and errors accumulate. Resume from a checkpoint. Do not start again from zero.
- With the Agent SDK, one session is one subprocess with files on the local disk. A container restart loses these files. Use a `SessionStore` adapter for transcripts and a volume or object store for other files.
- **Rainbow deployment:** old and new versions run at the same time, and the traffic moves gradually. Running agents are not interrupted.
- Long-running harness: an initializer agent makes a feature list, a progress file, a start script and a first commit. Each later session does one feature, tests it, commits it and updates the progress file.
- *Python comparison:* a checkpoint is like a generator that you can save to disk. A normal generator loses its position when the process stops.

**Facts: context and memory**

| Need | Mechanism |
|---|---|
| Replace old turns with a summary | Compaction (server side). The primary strategy for long conversations |
| Remove old tool results only | Context editing: `clear_tool_uses_20250919` (beta) |
| Control old thinking blocks | Context editing: `clear_thinking_20251015` (beta) |
| Keep facts between sessions | Memory tool. It is client side: your application stores the files |
| Many tools, few used | Tool search with `defer_loading: true` |
| New instruction in the middle of a conversation | Append a `role: "system"` message. Do not edit the top-level `system` field |

- Tool search: a typical setup with several servers can use approximately 55,000 tokens for definitions. Tool search usually removes more than 85% of this. Selection becomes worse when more than 30–50 tools are available.
- A change to `system` or `tools` makes the cache invalid for all that follows. An appended message keeps the cached prefix.
- *Python comparison:* the prompt cache is like `functools.lru_cache` with the full prefix as the key. One changed character makes a new key.

**Study:** [multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) · [harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) · [compaction](https://platform.claude.com/docs/en/build-with-claude/compaction) · [context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing) · [tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) · [Agent SDK hosting](https://code.claude.com/docs/en/agent-sdk/hosting)

---

## D2 Production Integration, Reliability, and Knowledge Grounding (20%)

**The guide says**
- Apply retry, backoff, circuit breakers, graceful degradation and fallbacks. Separate rate limits, refusals and context-window stops.
- Find the limit that controls the throughput: rate limits, token throughput or batch economics.
- Operate MCP servers, model migrations and prompt changes with versions, tests, gradual rollout and rollback.
- Evaluate retrieval, and find the stage that fails.

**Facts: failure classes**

| Signal | Meaning | Action |
|---|---|---|
| 429 with `retry-after` | Rate limit | Wait for `retry-after`, then retry with backoff and jitter |
| 429 without `retry-after`, code `enforced_spend_limit_reached` | Monthly spend cap | Do not retry. Request a higher limit |
| 529 or 5xx | Overload or server error | Backoff, circuit breaker, then failover |
| 400, 401, 403, 404 | Request or access error | Do not retry. Correct the cause |
| 200, `stop_reason: "max_tokens"` | Output is truncated | Raise `max_tokens` or continue the response |
| 200, `stop_reason: "model_context_window_exceeded"` | Context is full | Treat as truncated. Compact or trim |
| 200, `stop_reason: "refusal"` | Request is declined | Read `stop_details`. Discard partial output. Use a safety path or a fallback model |
| 200, `stop_reason: "pause_turn"` | A server tool loop paused | Send the content back to continue |

- A refusal has HTTP status 200, so error handlers and SDK retries do not find it. The same request on the same model gives the same refusal. The documentation describes a fallback to a different model.
- **Circuit breaker:** after many failures, stop the calls for a time, then test with one call. *Python comparison:* a decorator that counts exceptions and raises immediately while the circuit is open.
- **Graceful degradation:** give a smaller but useful result, for example a cached answer or a search without a summary.
- Before you use a cross-platform fallback, check that the feature exists there. Platforms do not have the same features.

**Facts: throughput**
- Limits are requests (RPM), input tokens (ITPM) and output tokens (OTPM) for each model class. The token bucket fills continuously, so a short burst can cause a 429 below the per-minute limit. A sharp increase can also cause a 429.
- For the default limits, `cache_read_input_tokens` does **not** count toward ITPM. A better cache hit rate gives more throughput.
- A high `max_tokens` value does not decrease the OTPM capacity.
- Batches: 50% lower price, up to 24 hours. Use a queue with backpressure for real-time work.
- Multi-tenant: give each tenant a quota, so that one tenant cannot use the full limit. Workspaces can have their own limits.

**Facts: retrieval**
- Less than approximately 200,000 tokens of knowledge: you can put all of it in the prompt with caching. RAG is then not necessary.
- Embeddings find meaning. BM25 finds exact text, for example an error code. **Hybrid search** uses both and combines the ranks.
- **Reranking** sorts many candidates and keeps the best ones.
- **Contextual retrieval** adds a short context to each chunk before the index. In Anthropic's tests, failed retrievals decreased by 49%, and by 67% with reranking.
- Agentic search has no index that can be stale, but it uses more tokens and time.
- Find the stage that fails: Is the document in the index? Is the correct chunk in the candidates? Is it in the final top results? Did the model use it?
- Grounding: citations, permission to say "I do not know", and confidence signals.

**Study:** [rate limits](https://platform.claude.com/docs/en/api/rate-limits) · [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback) · [contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval) · [citations](https://platform.claude.com/docs/en/build-with-claude/citations)

---

## D3 Observability and Production Monitoring (12%)

**The guide says**
- Instrument agent loops and tool calls with traces, metrics and logs, and obey privacy rules.
- Define SLIs and SLOs. Set alerts for quality drift, cost and unusual use.
- Analyze many traces with samples, groups and failure cohorts.

**Facts**
- OpenTelemetry (OTel) is the vendor-neutral standard. A **trace** is the full record of one request. A **span** is one step, for example a model call or a tool call.
- *Python comparison:* a span is like a `with` block that records its start, its end and its parent block.
- **SLI:** the measured value, for example "share of answers with a valid citation". **SLO:** the target, for example "99% in 30 days".
- HTTP 200 is not a quality signal. Measure task success, groundedness, refusal rate, `max_tokens` rate, cost for each task and cache hit rate.
- Claude Code exports metrics and events with `CLAUDE_CODE_ENABLE_TELEMETRY=1` and an OTLP exporter. Traces are a beta feature.
- Content is off by default. `OTEL_LOG_USER_PROMPTS=1` and `OTEL_LOG_TOOL_DETAILS=1` turn it on. A repository's own settings files cannot turn telemetry on. Use managed settings.
- With zero data retention, your telemetry can still store content. Record metadata (IDs, tokens, status), and remove or mask personal data.
- Cache diagnostics compares two requests and shows where the prefix is different: model, system, tools or messages.
- Sampling: keep all errors and slow or expensive runs, and a random part of the normal runs. Only errors in the sample hide the baseline.
- Averages hide problems. Divide the data by model version, tenant, tool, language and prompt version.

**Study:** [OpenTelemetry for the Claude API](https://platform.claude.com/docs/en/manage-claude/opentelemetry) · [Agent SDK observability](https://code.claude.com/docs/en/agent-sdk/observability) · [Claude Code monitoring](https://code.claude.com/docs/en/monitoring-usage) · [cache diagnostics](https://platform.claude.com/docs/en/build-with-claude/cache-diagnostics)

---

## D4 Advanced Debugging and Incident Response (10%)

**The guide says**
- Isolate the origin of a failure: model output, harness, tools or data. A refusal is also a failure class.
- Select triage, mitigation, rollback and communication. Then change the incident into evals, monitoring and postmortem findings.

**Facts**
- Read the trace from the end to the start. Find the **first** step that is wrong. Later errors are often only a result.
- Replay one step with the same input. If the input is already wrong, the model is not the cause.
- Order in an incident: find the impact, mitigate (roll back, fail over or disable), communicate, find the root cause, prevent.
- Two public postmortems show the same lessons:
  - Several changes at the same time looked like one general quality decrease. Each change affected a different part of the traffic.
  - A cache optimization cleared old thinking on every turn, not one time. The agent looked forgetful, and cache misses increased.
  - Internal evals did not show the problem at first. User reports were difficult to separate from normal variation.
- After the incident: add the failing cases to the regression suite, add the missing alert, and write a blameless postmortem with owners and dates.

**Study:** [Claude Code quality postmortem](https://www.anthropic.com/engineering/april-23-postmortem) · [three infrastructure bugs](https://www.anthropic.com/engineering/a-postmortem-of-three-recent-issues) · [troubleshoot tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/troubleshooting-tool-use)

---

## D5 Evaluation Engineering and Quality Assurance (12%)

**The guide says**
- Design golden sets, regression suites, behavior checks and CI/CD gates. Keep the suite valid.
- Calibrate LLM judges against human labels. Find bias, position effects and drift.
- Measure quality on live traffic: samples, A/B tests and feedback.

**Facts**
- Words: a **task** is one test. A **trial** is one attempt. A **grader** scores it. A **transcript** is the full record. The **outcome** is the final state of the environment.
- Grade the outcome, not the exact path. The agent can say "booked" when no booking is in the database.
- **pass@k:** at least one success in *k* trials. Use it when one good result is sufficient.
- **pass^k:** all *k* trials succeed. Use it when each user needs a correct result. *Python comparison:* `any(trials)` and `all(trials)`. With 75% for each trial and 3 trials, pass^3 is approximately 42%.
- **Capability evals** start with a low pass rate. **Regression evals** must stay near 100%.
- A 0% pass rate in many trials usually shows a broken task, not a weak agent.
- **Saturation:** a suite at 100% cannot show an improvement. **Contamination:** the test data is in the prompt, the examples or the training data.
- Agentic evals: resource limits change the score. Keep CPU, memory and time equal, and report infrastructure errors separately.
- Judge: use a clear rubric, change the order of the two answers, and compare with human labels. Measure again after each change of the judge model.
- Retrieval metrics: precision and recall for the search, groundedness for the answer. Measure them separately.

**Study:** [evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) · [infrastructure noise](https://www.anthropic.com/engineering/infrastructure-noise) · [writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)

---

## D6 Cost and Latency Optimization at Scale (8%)

**The guide says**
- Model and forecast cost. Use routing, cascades, caching, batches and budgets for each tenant.
- Separate time to first token (TTFT) from total latency. Use streaming, parallel tools, cache checkpoints and effort.

**Facts**
- Measure the cost for each **completed task**, not for each token. A cheap model that needs three attempts can cost more.
- First use the savings that do not decrease quality: caching, less useless context, and batches. Then change the model or the effort, with an eval.
- In Anthropic's tests, prompt caching was usually the largest lever. A read costs 0.1× the input price. A 5-minute write costs 1.25×.
- Prompt order for caching: tools, static system prompt, project context, session context, messages.
- The cache belongs to one model. If you change the model in the middle of a session, you pay for the full prefix again. Give the other task to a subagent with a different model.
- **Cascade:** a cheap model first, and a strong model only when a check fails.
- TTFT: streaming, a cached prefix and a shorter prompt help. Total time: fewer output tokens, parallel tool calls and lower effort help.
- Streaming does not decrease the total time.

**Study:** [cost and intelligence](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) · [prompt caching lessons](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything) · [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)

---

## D7 Runtime Guardrails and Production Security (11%)

**The guide says**
- Use layers: input and output filters, PII redaction, hooks, sandbox, approvals and refusal handling. Tune false positives and false negatives.
- Know the attack surface: prompt injection, tool and memory poisoning, exfiltration, and unsafe autonomy.
- Use OWASP Top 10 for LLM Applications and NIST AI RMF (with its Generative AI Profile).
- Use agent identity, workload identity federation, least privilege and audit logs.

**Facts**
- **The dangerous combination:** private data + untrusted input + external communication. Remove one of the three to close the path.
- Put untrusted content only in `tool_result` blocks, never in the system prompt.
- People approve approximately 93% of permission prompts in Anthropic's data. Many prompts cause approval fatigue. Use a sandbox for routine work and ask only for high-risk actions.
- An approved domain can also be an exfiltration path. Check the destination account and the data, not only the domain.
- Keep credentials outside the sandbox. A proxy adds the key to the request, so the agent never sees it.
- **Workload Identity Federation (WIF):** a workload shows a short-lived OIDC token from its identity provider and gets a short-lived Claude token. There is no static API key.
  - Issuer: who signs the token. Federation rule: which claims are accepted. Service account: the identity that the workload uses.
  - *Python comparison:* a context manager that gives you a temporary credential and removes it at the end, not a constant in a settings file.
- Memory poisoning: an attacker writes a false "fact" that a later session trusts. Validate writes, record the source and separate the tenants.
- For an irreversible action, use a deterministic check or a person. A classifier alone is probabilistic.

**Study:** [how we contain Claude](https://www.anthropic.com/engineering/how-we-contain-claude) · [secure deployment](https://code.claude.com/docs/en/agent-sdk/secure-deployment) · [prompt injection](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) · [WIF](https://platform.claude.com/docs/en/manage-claude/workload-identity-federation)

---

## D8 Agent Fleet Operations for Software Delivery (10%)

**The guide says**
- Run parallel agents in isolated worktrees. Divide the work, and plan merges and conflicts.
- Start AI code review in shadow mode. Calibrate it before it can block a merge.
- Run agents without a person: goals, schedules and events, with checkpoints, notifications and escalation.
- Configure the full organization: managed settings, MCP allowlists, telemetry, gateway and shared assets.

**Facts**
- `claude --worktree <name>` starts a session in its own git worktree and branch. It isolates files, not databases or ports. A `.worktreeinclude` file copies files such as `.env`.
- *Python comparison:* a worktree is like a separate `venv` for each task. The tasks share the source, but they do not overwrite each other.
- Divide the work by files or modules with clear interfaces. Two agents must not change the same file.

| Start of the next turn | Mechanism |
|---|---|
| The last turn ended and the condition is not met | `/goal`: a separate model checks the condition |
| A time interval passed | `/loop` |
| Your own script decides | Stop hook |
| No session is open | Scheduled task |

- **Shadow mode:** the AI review runs, but developers do not see it as a gate. Compare it with human review and with real bugs. Then show comments. Then, possibly, block merges.
- Claude Code's managed Code Review posts findings, but it does not approve or block a pull request.
- MCP control: `allowedMcpServers` with `allowManagedMcpServersOnly: true` permits only approved servers. `managed-mcp.json` gives each user a fixed set.
- Unattended runs need: limits for time, turns and cost, a checkpoint, a verifiable end condition, a notification, and a clear escalation.

**Study:** [worktrees](https://code.claude.com/docs/en/worktrees) · [run agents in parallel](https://code.claude.com/docs/en/agents) · [goals](https://code.claude.com/docs/en/goal) · [managed MCP](https://code.claude.com/docs/en/managed-mcp) · [Code Review](https://code.claude.com/docs/en/code-review)

---

## Lessons on the prep page (sign-in necessary)

I could not read these lessons. Study them on the [prep page](https://anthropic-partners.skilljar.com/path/claude-certified-developer-professional).

| Domain | Lessons to open first |
|---|---|
| D1 | Designing effective subagents · Building your first managed agent · Sharing skills · Context management |
| D2 | Streaming tool calls · Web search · CI/CD integration and deployment |
| D3 | Visibility: what you can measure · Closing the loop on metrics · Managing spend |
| D4 | Triage on-call alerts and diagnose incidents · Draft the incident postmortem |
| D5 | Continuous evals in CI · Creating tools that Claude picks |
| D6 | Parallel tool calling · Cut the cost of tool-heavy workflows · Choosing the right model |
| D7 | Hooks as approval gates · Permission modes · Trust it: Verifying unsupervised runs |
| D8 | Parallel sessions and subagents · AI in the PR review loop · Scheduled tasks and headless · Governing customizations |

## Difference from your Foundations notes

- **Refusal:** the Foundations notes say "do not retry". That is still correct for the same model. For CCDV-P, also know the next step: a safety path, or a fallback to a different model.
