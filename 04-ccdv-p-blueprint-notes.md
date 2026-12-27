# CCDV-P blueprint notes (exam guide v1.0)

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/01-full-study-notes|Foundations notes (M2–M5)]]

These notes follow the official **CCDV-P exam guide, version 1.0, effective November 2026**. The exam assumes that you know the CCDV-F content.

- Official guide: [CCDV-P exam guide (PDF)](https://cc.sj-cdn.net/instructor/6nizmqk8tpzpfjvt6qmmav7rh/public/1794947325/Claude_Certified_Developer-Professional_Exam_Guide.pdf)
- Official prep page: [Developer Professional prep courses](https://anthropic-partners.skilljar.com/path/claude-certified-developer-professional)
- Read on 2026-12-27.

**How to read these notes.** The guide gives the skills but few product details. Thus, each domain has two parts:
- **The guide says:** the skills that the exam measures.
- **Facts:** details from the official documentation, articles and prep lessons. The guide does not promise that these details are in the exam. Beta headers and limits can change.

The section "Lesson checklist" has all 47 lessons on the prep page.

**Notes for each module of the prep page:**

- [[claude-dev-exam-prep/ccdv-p-modules/d1-agent-architecture|D1 notes: Agent architecture]]: 12 lessons: subagents, tool use, managed agents, context, skills and plugins.
- [[claude-dev-exam-prep/ccdv-p-modules/d2-production-integration|D2 notes: Production integration]]: 2 lessons: web search with citations, and Claude in the CI/CD pipeline.
- [[claude-dev-exam-prep/ccdv-p-modules/d3-observability|D3 notes: Observability]]: 3 lessons: records and retention, control bands, and spend.
- [[claude-dev-exam-prep/ccdv-p-modules/d4-incident-response|D4 notes: Incident response]]: 4 lessons: alert triage, escalations, and internal and customer postmortems.
- [[claude-dev-exam-prep/ccdv-p-modules/d5-evaluation|D5 notes: Evaluation]]: 3 lessons: tool definitions, evals in CI, and drift in production.
- [[claude-dev-exam-prep/ccdv-p-modules/d6-cost-latency|D6 notes: Cost and latency]]: 6 lessons: streaming, parallel tools, caching, model choice, thinking and effort.
- [[claude-dev-exam-prep/ccdv-p-modules/d7-guardrails-security|D7 notes: Guardrails and security]]: 9 lessons: MCP, hooks, approval gates, permission modes, connectors and Claude Tag.
- [[claude-dev-exam-prep/ccdv-p-modules/d8-fleet-operations|D8 notes: Fleet operations]]: 8 lessons: parallel sessions, feedback loops, PR review, schedules and governance.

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

| Domain | Weight | Questions in each mock exam |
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

**Facts: when to use a subagent**
- Ask one question: does the main thread need the intermediate work? If no, use a subagent. If yes, keep the work in the main thread.
- Good: research, code review with a fresh context, and work that needs a different system prompt.
- Bad: an "expert" persona with no new ability, a pipeline where each step needs the discoveries of the last step, and a test runner that hides the full output.
- *Python comparison:* a subagent is like a function call. The local variables stay inside, and only the `return` value comes back.
- The `description` has two functions. It controls when the subagent starts, and it shapes the prompt that the main agent writes for it.
- An output format gives the subagent a clear stop point. Add a section for obstacles and workarounds, so that the main thread does not find them again.
- Give only the necessary tools: `Read`, `Grep` and `Glob` for research, `Bash` for a reviewer, `Edit` and `Write` only for an agent that changes code.

**Facts: Managed Agents**
- Anthropic runs the agent loop and stores the session. You send events and read events.

| Part | Meaning |
|---|---|
| Agent | Model, system prompt and tools. You can use it again in many sessions |
| Environment | The sandbox: cloud or self-hosted, packages and network rules |
| Session | One run of an agent in an environment |
| Events | Messages in and out, for example `agent.message`, `agent.tool_use` and `session.status_idle` |

- Open the event stream **before** you send the first message. The stream does not show earlier events.
- `session.status_idle` does not always mean "done". Read `stop_reason.type`: `end_turn` is complete, and `requires_action` needs an answer from you.
- After a lost connection: open a new stream, list the past events, and ignore the duplicates.
- Network type `limited` permits only the hosts in `allowed_hosts`. Use `unrestricted` only when you cannot list the hosts.
- Other parts: memory stores, permission policies, and outcomes. For an outcome, a separate grader checks the result against a rubric, and the agent tries again.
- Multiagent (beta): **subagents** for work that needs follow-up messages, **dynamic workflows** for many pieces in parallel, and an **advisor** model for guidance only. Delegation is one level deep, with a maximum of 25 child threads at a time.
- Use your own loop when you need full control. Use Managed Agents when the loop is long, uses files, or must survive a lost connection.

**Facts: tools, MCP and skills**
- Claude requests a tool, and your code runs it. A tool definition has a name, a description and an input schema. The SDK **tool runner** (beta) does the loop for you.
- **Tools** are for your own systems. **Skills** are for your procedures. **MCP** is for services that a different company maintains.
- MCP connector (beta): declare the server in `mcp_servers`, and add an `mcp_toolset` in `tools`. For read-only access, set `default_config: {"enabled": false}` and enable each safe tool in `configs`. The API ignores an unknown tool name without an error. The server must have a public HTTPS URL.
- Claude Code MCP scopes: local (you, this project), user (you, all projects) and project (`.mcp.json` in git, the full team).

| Share a skill with | Method |
|---|---|
| One repository | `.claude/skills/` in git |
| Many repositories | A plugin in a marketplace |
| The full organization, mandatory | Managed settings. These skills override personal and project skills with the same name, but not plugin skills |

- A new subagent does not see the skills that you already used. It can find skills through the `Skill` tool. The `skills` field of a custom subagent loads the full skills at the start.
- **Plugin:** one package with skills, subagents, hooks and MCP servers. Only `name` is necessary in `plugin.json`, and it becomes the namespace: `/plugin-name:skill-name`. Use `${CLAUDE_PLUGIN_ROOT}` in hook paths.
- A plugin runs code with your privileges. Before you install it, read `hooks/hooks.json`, `.mcp.json`, `bin/` and `plugin.json`. Its hooks run together with your hooks.
- Test a skill before you share it: run realistic prompts with and without the skill, compare the pairs, and change one thing at a time. Also test that the skill starts for different wordings.
- A skill is advice. If a policy must always hold, add a hook and a check on the pull request.

**Facts: steer a long session**
- Claude Code: `/compact <what to keep>` continues the same work. `/clear` starts new work. `/context` shows what uses the space. Rewind (Esc two times on an empty prompt) goes back to a checkpoint.
- Just-in-time context: give the agent a tool to get a document section. Do not put the full book in the prompt.
- In server-side compaction, `max_tokens` also limits the summary. If it is too low, the summary can stop early with no error, and the lost details do not come back.

**Study:** [multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) · [harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) · [compaction](https://platform.claude.com/docs/en/build-with-claude/compaction) · [context editing](https://platform.claude.com/docs/en/build-with-claude/context-editing) · [tool search](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) · [Agent SDK hosting](https://code.claude.com/docs/en/agent-sdk/hosting) · [multiagent orchestration](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration) · [building with Managed Agents](https://claude.com/blog/building-with-claude-managed-agents) · [Agent Skills](https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills) · [context engineering cookbook](https://platform.claude.com/cookbook/tool-use-context-engineering-context-engineering-tools) · [talk: memory and dreaming](https://claude.com/code-with-claude/session/sf-memory-and-dreaming-for-self-learning-agents)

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

**Facts: streams**
- An error can occur in a stream **after** HTTP 200. The SDK does not retry it. Your code must catch it.
- Recovery on Claude 4.6 and later: keep the partial text, then send a **user** message that contains it and tells Claude to continue. On Claude 4.5 and earlier, put the partial text at the start of an assistant message.
- You cannot recover part of a `tool_use` or thinking block. Continue from the last text block. With structured outputs or strict tools, discard the partial output and send the request again.
- A streamed tool call gives the tool name first, in `content_block_start`. The input comes in `input_json_delta` pieces. Show "Looking up project..." immediately, but parse the JSON only when the block is complete.
- `stream.get_final_message()` gives the same object as `messages.create()`, so the remaining tool loop does not change.
- Keep the `request_id` of each error. Support can find the request with it.

**Facts: web search and citations**
- Web search is a **server tool**. You add one entry to `tools`, and you do not write a handler. Each search has a price in addition to the tokens.
- `allowed_domains` limits the results. Write `example.com`, not `https://example.com`. Subdomains are included.
- With `web_search_20260209` or later on Claude 4.6 or later, code filters the results before they enter the context (dynamic filtering). If you show the answer to users, you must show citations. The sources do not agree here: the lesson says that dynamic filtering does not return citations at this time, but the [API documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) says that citations are always on. Check your own response. If it has no citations, set `allowed_callers: ["direct"]`.
- The answer can have many text blocks. Join all of them.
- For your own content, send `search_result` blocks in a tool result or in a user message. Set `citations.enabled` to `true`. It is off by default, and all search results in one request must have the same setting.
- To reduce hallucinations: permit "I do not know", get exact quotes first for long documents, and remove each claim that has no quote.

**Facts: Claude in the CI/CD pipeline**
- Start with read-only steps, for example `claude -p` to find why a build failed. Then add write steps. All changes arrive as a pull request, never directly on `main`.
- Make deployment an MCP server for each environment with three tools: release, status and rollback. Permission rules see the server and tool names, not the arguments. Thus, a separate server lets an allowlist separate staging from production.
- Development: the agent deploys freely. Staging: ask, or permit the pipeline on `main`. Production: a hook blocks the release until a person approves it.
- Give a job only the token of its environment. Practice the rollback in staging often.

**Study:** [rate limits](https://platform.claude.com/docs/en/api/rate-limits) · [stop reasons](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) · [refusals and fallback](https://platform.claude.com/docs/en/build-with-claude/refusals-and-fallback) · [contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval) · [citations](https://platform.claude.com/docs/en/build-with-claude/citations) · [API errors](https://platform.claude.com/docs/en/api/errors) · [streaming](https://platform.claude.com/docs/en/build-with-claude/streaming) · [search results](https://platform.claude.com/docs/en/build-with-claude/search-results) · [reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) · [contextual retrieval cookbook](https://platform.claude.com/cookbook/capabilities-contextual-embeddings-guide) · [RAG cookbook](https://platform.claude.com/cookbook/capabilities-retrieval-augmented-generation-guide)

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

**Facts: records for an organization**

| Record | It answers | Content of messages? |
|---|---|---|
| Compliance API | What was said and shared? | Yes, with activity events |
| Audit log | Who did what, and when? | No, metadata only |
| OpenTelemetry | How does the system run? | Usually off by default |

- Turn on the Compliance API before users get access. You cannot fill the gap later. Give the record to a named reviewer.
- Retention: a custom window is 30 days or more, and it applies to the full organization. If you make it shorter, the deleted content does not come back.
- Inference hooks send each prompt to your server for an allow or deny decision before Claude answers.

**Facts: from a metric to an action**
- A **control band** is the normal range of a metric: the mean and the standard deviation (σ) of the last 30 days. *Python comparison:* `statistics.mean()` and `statistics.stdev()` on the old readings, without the newest one.
- A fixed script detects the problem. The model does not detect it. The model only diagnoses and proposes.

| Level | Action |
|---|---|
| Above 1σ | Log only. This occurs often by chance |
| Above 2σ, or a slow drift | Start Claude with read-only tools to diagnose |
| Above 3σ | Claude can propose a pull request or start a runbook that is already approved |

- Drift rules find a slow change that never goes above 3σ, for example 8 readings in sequence above the mean.
- Remove past outages from the baseline. If you do not, the band becomes too wide and hides the next incident.

**Facts: spend**
- Tokens cause most of the cost, not the number of users. The default model and default effort usually move the cost more than a change of the cap.
- When a team requests a higher cap, first look at the model and the effort of its routine work.
- Use the dashboard for the regular review, and the Analytics API for finance reports and chargeback.

**Study:** [OpenTelemetry for the Claude API](https://platform.claude.com/docs/en/manage-claude/opentelemetry) · [Agent SDK observability](https://code.claude.com/docs/en/agent-sdk/observability) · [Claude Code monitoring](https://code.claude.com/docs/en/monitoring-usage) · [cache diagnostics](https://platform.claude.com/docs/en/build-with-claude/cache-diagnostics) · [OpenTelemetry cookbook](https://platform.claude.com/cookbook/observability-opentelemetry-tracing) · [agent observability article](https://claude.com/resources/articles/agent-observability-on-the-claude-platform)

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

**Facts: Claude in the incident process**
- On-call: Claude reads each alert, then posts what broke, the probable cause and a proposed fix in the alert thread. The rollback waits for the approval of the on-call engineer.
- Before you approve a rollback, check that the deployment came before the change in the metric.
- Escalations: Claude sets a severity, finds related tickets and drafts a reply. It mentions a person only for a P1. A person sends the reply.
- Postmortem: ask for a timeline with timestamps from the incident channel, not a summary from memory. Separate the root cause from the contributing factors. Give each action an owner. Tell Claude to mark the parts that are not certain.
- Customer postmortem: write how many customers and for how long. Remove the internal appendix (suspected deployments, customer quotes) before you send it.

**Facts: tool failures**

| Symptom | Part to change |
|---|---|
| Wrong tool, or too many calls | The description. Combine tools that overlap |
| Wrong format or type of a value | The parameter description and `input_examples` |
| The API rejects the next request | Send one `tool_result` for each `tool_use` block |
| One failed tool stops the loop | Return a `tool_result` with `is_error: true` and tell Claude what to do next |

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

**Facts: evals in CI and in production**

| When | What | Note |
|---|---|---|
| Each pull request | A small smoke eval (the lesson uses 10 of 50 cases) | Make it a **required** check. Without that, a red result is only a warning |
| Change of prompt or model | The full suite | Use the Batch API. No person waits for it |
| Each night | A judge scores 1–5% of the live traffic | Alert when the score is more than 2 standard deviations below the recent average |

- In a batch, results can arrive in any sequence. Match them with a unique `custom_id`. Read `request_counts` before you calculate the score, because some requests can fail or expire.
- **Drift:** real inputs change, so CI stays green while the live answers become worse. Add each live failure to the suite.
- For a coding agent, start with 20–50 real tasks. Run the evals when `CLAUDE.md`, a skill or a hook changes. This configuration is also code.
- Each eval has a prompt, the folders that the run can change, and checks. Add a check that the expected file changed. Without it, a run that does nothing can pass.
- Do not let the agent see or change its checks. Do not use `--bare` here, because it ignores the files that you test.
- A required check with a `paths` filter can stay "pending" and block the merge. Start the workflow each time, and exit early when nothing changed.

**Facts: tool definitions**
- Claude sees only the definition and the results of a tool, not its code. Write three or four sentences or more: what it does, when to use it and when not, the parameters, and what it does not return.
- In the lesson's example, better descriptions and fewer tools (from 6 to 3) increased the score from 14 to 26 of 30 with the same model.
- Each `input_examples` item must agree with the schema. If it does not, the API returns 400.

**Study:** [evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) · [infrastructure noise](https://www.anthropic.com/engineering/infrastructure-noise) · [writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) · [tool evaluation cookbook](https://platform.claude.com/cookbook/tool-evaluation-tool-evaluation)

---

## D6 Cost and Latency Optimization at Scale (8%)

**The guide says**
- Model and forecast cost. Use routing, cascades, caching, batches and budgets for each tenant.
- Separate time to first token (TTFT) from total latency. Use streaming, parallel tools, cache checkpoints and effort.

**Facts**
- Measure the cost for each **completed task**, not for each token. A cheap model that needs three attempts can cost more.
- First use the savings that do not decrease quality: caching, less useless context, and batches. Then change the model or the effort, with an eval.
- In Anthropic's tests, prompt caching was usually the largest lever. A read costs 0.1× the input price on most models. It costs 0.05× on Opus 5.5 and 5.6 and Sonnet 5.5 and 5.6, and 0.025× on Fable 5.1 and 5.2 ([prices](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), read on 2026-12-28). A 5-minute write costs 1.25×.
- Prompt order for caching: tools, static system prompt, project context, session context, messages.
- The cache belongs to one model. If you change the model in the middle of a session, you pay for the full prefix again. Give the other task to a subagent with a different model.
- **Cascade:** a cheap model first, and a strong model only when a check fails.
- TTFT: streaming, a cached prefix and a shorter prompt help. Total time: fewer output tokens, parallel tool calls and lower effort help.
- Streaming does not decrease the total time.

**Facts: tool-heavy work**
- Each request sends all the earlier tool results again. Print `usage.input_tokens` for each request to find the part that grows.
- **Programmatic tool calling:** Claude writes a script that calls your tools in a container. Only the printed output enters the context. *Python comparison:* a loop that reads 40 files and prints one line, not 40 `print(file)` calls.
  - Add the code execution tool, set `allowed_callers` on each tool, send the container ID back, and describe the shape of each result.
  - Good for many independent lookups. It helps little when Claude must think about each result.
  - It does not support tools with `strict: true`.
- **Parallel tools:** one response can have many `tool_use` blocks. Run them together (for example with `ThreadPoolExecutor`), and return all results in **one** user message. Separate messages teach Claude to make fewer parallel calls.
- Run tools one after the other when they change data or need a fixed sequence.
- Cache facts: put `cache_control` on the last tool to cache all tool definitions. A 1-hour write costs 2×. A prefix that is too short is not cached, and there is no error. The total input is `input_tokens` + `cache_read_input_tokens` + `cache_creation_input_tokens`.
- Batch limits: 100,000 requests or 256 MB. Results stay available for 29 days. Use the 1-hour cache for shared context.

**Facts: model, thinking and effort**

| Start with | For |
|---|---|
| Haiku | Simple tasks in high volume: classification, extraction, routing |
| Sonnet | Small tasks with a clear scope |
| Opus | Most tasks, and when you are not sure |
| Fable | The most difficult and longest tasks |

- To improve a result, change the **effort first**, then the model. Test with the same examples after each change.
- Effort controls how much the model works. The model controls how much it can do. If more effort does not help, change the model and start again at its default effort.
- Too low: the work stops early. Too high: more tokens, more time and work that you did not request.
- Effort goes in `output_config: {"effort": ...}`. The levels are `low`, `medium`, `high`, `xhigh` and `max`. The same name does not mean the same work on a different model.
- **Adaptive thinking:** Claude decides when to think and how much. The thinking text is hidden unless you set `display: "summarized"`. Send the thinking blocks back without changes in a tool loop.
- Thinking helps with logic, debugging and trade-offs. It adds cost and time to simple classification.
- Thinking tokens count toward `max_tokens`. A small limit can stop the response before any text.

**Study:** [cost and intelligence](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence) · [prompt caching lessons](https://claude.com/blog/lessons-from-building-claude-code-prompt-caching-is-everything) · [prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) · [batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing) · [cost cookbook](https://platform.claude.com/cookbook/cost-optimization-cost-optimization) · [reduce cost, improve performance](https://claude.com/blog/reducing-cost-and-improving-performance-with-claude-platform) · [talk: caching at GitHub scale](https://claude.com/code-with-claude/session/sf-caching-harnesses-and-advisors-building-on-claude-at-github-scale)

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

**Facts: hooks**
- A rule in `CLAUDE.md` is a request. A hook is code that runs at a fixed point. *Python comparison:* a hook is like a decorator that checks the arguments before the function runs.

| Hook result | Effect |
|---|---|
| Exit 0 | Continue. Claude Code reads JSON from the output |
| Exit 2 | Block, on events that can block. Claude reads `stderr` as the reason |
| Exit 1 or other | **Does not block** by default |
| JSON `permissionDecision` | `allow`, `deny` or `ask` (only in `PreToolUse`) |

- `PreToolUse` can stop an action. `PostToolUse` is too late to stop it, but Claude reads the message and can correct the result. A `Stop` hook keeps Claude at work until a check passes.
- For a `Stop` hook that runs tests, use JSON `{"decision": "block", "reason": "..."}` with exit 0. In some cases, exit 2 lets Claude stop.
- `updatedInput` replaces the full input. Include the fields that you do not change.
- **Fail open or closed:** a hook that cannot start usually lets the action continue. Set `onFailure: "block"` for a gate.
- An `Edit|Write` hook does not see a file change from a shell command. Do the same check on the pull request.
- **Approval gate:** `ask` is for the person in the session. For a different approver, the hook looks for a recorded approval, for example a change ticket, and denies the action until it exists. The reason must tell how to get the approval. In a run without a person, `ask` becomes a denial.
- Put mandatory hooks in managed settings with `allowManagedHooksOnly`. A user can turn off hooks in the project settings.

**Facts: permission modes**

| Mode | Use |
|---|---|
| Manual | Approve most actions yourself |
| Accept edits | File edits without a prompt. You review later |
| Plan | Research and a proposal only |
| Auto | A classifier examines most actions before they run |
| `dontAsk` | CI and schedules. It denies all that is not approved before |
| Bypass permissions | Only in an isolated container or VM |

- The auto mode classifier checks the **intent**, not whether the code is correct. Add a `Stop` hook that runs the tests.
- A denied `WebFetch` does not stop `curl` in the shell. The sandbox network rules do.

**Facts: check a run that nobody watched**
- The less you watched, the more you must verify. Read the **diff** first, not the summary. Look for files outside the plan. Plain `git diff` does not show new files, so also run `git status`.
- Then use tests as a gate, the JSON result and exit code, and a review in a fresh context.

**Facts: identity and connectors**
- A connector works only when three gates are open: the organization, the role of the group, and the member's own sign-in. Enterprise-managed authorization can do the third gate centrally.
- Start with read-only access. Give write access later, with the approval of the risk owner.
- A personal assistant uses **your** identity. A multiplayer agent (for example Claude Tag in Slack) has its **own** identity, credentials and shared memory. Thus, the team decides its access, and the audit log shows its name.
- Claude Tag access comes from the Slack page, the workspace and the channel together. A narrower level only adds access. For the same host, the narrowest credential is used, with no fallback.
- If a public channel has a credential, each person who joins can use it. Keep powerful credentials in private channels. Set a spend limit for the organization and for each channel.

**Study:** [how we contain Claude](https://www.anthropic.com/engineering/how-we-contain-claude) · [secure deployment](https://code.claude.com/docs/en/agent-sdk/secure-deployment) · [prompt injection](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) · [WIF](https://platform.claude.com/docs/en/manage-claude/workload-identity-federation) · [CISO guide to agentic AI](https://claude.com/blog/ciso-guide-to-agentic-ai)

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

**Facts: parallel work and feedback**
- Start with two or three sessions. The limit is the number of results that one person can review correctly.
- Tasks that share files go in one session, one after the other. A new worktree starts from the remote default branch, unless `worktree.baseRef` is `"head"`.
- Give Claude a way to check its work: one command that returns a non-zero exit code on failure, a clear target, or a screenshot.
- Bug fix: write a failing test first, commit it, then ask for the fix. Do not let the agent change the test. Check the test files in the diff.

**Facts: review**

| | Managed Code Review | GitHub Action (`claude-code-action`) |
|---|---|---|
| Does | Posts findings on pull requests | Any job: fix, triage, scheduled work |
| You maintain | Nothing | A workflow file |
| Limits | Does not approve, block or push | `--max-turns`, `--allowedTools`, `--permission-mode dontAsk` in `claude_args` |

- `REVIEW.md` contains the review policy: the passes, the meaning of "Important", a maximum number of nits, and the paths to ignore.
- When the review finds the same mistake two times, add the rule to `CLAUDE.md`.
- A person must approve. A bot approval can count toward a simple number of approvals, so require a review from **code owners** who are people.

**Facts: where to run the work**

| Need | Use |
|---|---|
| Repeated work with no server | Cloud scheduled task: a cron time, an API call or a GitHub event. At most one run each hour, from a fresh clone |
| Your own environment or pipeline | Headless mode: `claude -p`, with `--output-format json` and `--json-schema` |
| CI that depends less on the machine | `--bare`. It ignores hooks, skills, plugins, MCP servers and `CLAUDE.md` |
| Claude Code in your own product | Agent SDK |
| Continue local work from a phone | Remote Control. Your computer must stay on |
| Your computer will be off | Cloud session. It has only the pushed code. Push the results that you want to keep |
| Repeated work for a team in Slack | A Claude Tag routine. It belongs to the channel, and it continues when its author leaves |

- Remove the connectors that a scheduled task does not need. A new task can use all of them, also to write.
- Say what to do when there is nothing to report, for example "post nothing".

**Facts: control of shared assets**

| Policy | Settings |
|---|---|
| Free to build, review before it spreads | Skill sharing on, publishing "Requires review" |
| Central team only | Sharing off, publishing "Off" |
| Fully open | All sharing on, publishing "Open" |

- A stricter rule does not remove a skill that is already published. Examine the old skills too.
- `strictKnownMarketplaces` limits the plugin sources. `disableBypassPermissionsMode` stops bypass mode. `allowManagedPermissionRulesOnly` ignores the permission rules of users and projects.
- Use MDM to deliver managed settings when you need strong control. Settings from the admin console are easier to avoid on a device that you do not manage.

**Study:** [worktrees](https://code.claude.com/docs/en/worktrees) · [run agents in parallel](https://code.claude.com/docs/en/agents) · [goals](https://code.claude.com/docs/en/goal) · [managed MCP](https://code.claude.com/docs/en/managed-mcp) · [Code Review](https://code.claude.com/docs/en/code-review) · [dynamic workflows cookbook](https://platform.claude.com/cookbook/claude-agent-sdk-08-dynamic-workflows) · [cloud session or Remote Control](https://academy.claude.com/tutorials/cloud-session-or-remote-control)

---

## Lesson checklist: all 47 lessons on the prep page

The prep page has 46 lessons in 8 courses, and a link to 1 more public lesson ("Evals in production"). Your progress counts only on the [prep page](https://anthropic-partners.skilljar.com/path/claude-certified-developer-professional) (sign-in necessary). The links below open public lessons with the same titles on Claude Academy. I used the public lessons for these notes. I compared one lesson ("Designing effective subagents"), and the text was the same on the prep page. The other lessons can be different.

**D1 Architecture**

- [ ] [What is tool use?](https://academy.claude.com/courses/claude-platform-101/what-is-tool-use)
- [ ] [What are subagents?](https://academy.claude.com/courses/introduction-to-subagents/what-are-subagents)
- [ ] [Designing effective subagents](https://academy.claude.com/courses/introduction-to-subagents/designing-effective-subagents)
- [ ] [Using subagents effectively](https://academy.claude.com/courses/introduction-to-subagents/using-subagents-effectively)
- [ ] [What are managed agents?](https://academy.claude.com/courses/claude-platform-101/what-are-managed-agents)
- [ ] [Building your first managed agent](https://academy.claude.com/courses/claude-platform-101/building-your-first-managed-agent)
- [ ] [Sharing skills](https://academy.claude.com/courses/introduction-to-agent-skills/sharing-skills)
- [ ] [Validating skills for plugins](https://academy.claude.com/courses/introduction-to-claude-cowork/validating-skills-for-plugins)
- [ ] [Plugins](https://academy.claude.com/courses/claude-code-in-action/plugins)
- [ ] [Skills as institutional knowledge](https://academy.claude.com/courses/ai-native-sdlc-playbook/skills-as-institutional-knowledge)
- [ ] [Context management](https://academy.claude.com/courses/claude-platform-101/context-management)
- [ ] How context affects Claude's performance and cost (I found no public page with this title. Read it on the prep page, or read the summary in the [[claude-dev-exam-prep/ccdv-p-modules/d1-agent-architecture|D1 module notes]].)

**D2 Integration**

- [ ] [Web search: Answers from the sites you trust](https://academy.claude.com/courses/tool-use-with-the-messages-api/web-search)
- [ ] [CI/CD integration and deployment](https://academy.claude.com/courses/ai-native-sdlc-playbook/ci-cd-integration-and-deployment)

**D3 Observability**

- [ ] [Visibility: what you can measure](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/visibility-what-you-can-measure)
- [ ] [Closing the loop on metrics](https://academy.claude.com/courses/ai-native-sdlc-playbook/closing-the-loop-on-metrics)
- [ ] [Managing spend](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/managing-spend)

**D4 Debugging**

- [ ] [Triage on-call alerts and diagnose incidents](https://academy.claude.com/use-cases/triage-on-call-alerts-and-diagnose-incidents)
- [ ] [Triage escalations automatically and alert a person only for a P1](https://academy.claude.com/use-cases/watch-the-escalations-channel-and-page-only-for-p1)
- [ ] [Draft the incident postmortem](https://academy.claude.com/use-cases/incident-postmortem)
- [ ] [Support incident postmortem](https://academy.claude.com/use-cases/support-incident-postmortem)

**D5 Evaluation**

- [ ] [Creating tools that Claude picks](https://academy.claude.com/courses/tool-use-with-the-messages-api/creating-tools-that-claude-picks)
- [ ] [Continuous evals in CI](https://academy.claude.com/courses/ai-native-sdlc-playbook/continuous-evals-in-ci)
- [ ] [Evals in production: CI, batch, and drift](https://academy.claude.com/courses/introduction-to-evals/evals-in-production)

**D6 Cost and latency**

- [ ] [Streaming tool calls: No more frozen spinners](https://academy.claude.com/courses/tool-use-with-the-messages-api/streaming-tool-calls)
- [ ] [Parallel tool calling: Cut the latency](https://academy.claude.com/courses/tool-use-with-the-messages-api/parallel-tool-calling)
- [ ] [Cut the cost of tool-heavy workflows](https://academy.claude.com/courses/tool-use-with-the-messages-api/cut-the-cost-of-tool-heavy-workflows)
- [ ] [Choosing the right model](https://academy.claude.com/courses/claude-platform-101/choosing-the-right-model)
- [ ] [What is thinking?](https://academy.claude.com/courses/claude-platform-101/what-is-thinking)
- [ ] [Choosing the right effort level in Claude Code](https://academy.claude.com/tutorials/choosing-the-right-effort-level-in-claude-code)

**D7 Security**

- [ ] [MCP](https://academy.claude.com/courses/claude-platform-101/mcp)
- [ ] [Hooks (Claude Code 101)](https://academy.claude.com/courses/claude-code-101/hooks)
- [ ] [Hooks](https://academy.claude.com/courses/claude-code-in-action/hooks)
- [ ] [Hooks as approval gates](https://academy.claude.com/courses/ai-native-sdlc-playbook/hooks-as-approval-gates)
- [ ] [Permission modes](https://academy.claude.com/courses/claude-code-in-action/permission-modes)
- [ ] [Trust it: Verifying unsupervised runs](https://academy.claude.com/courses/claude-code-in-action/trust-it-verifying-unsupervised-runs)
- [ ] [Connectors](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/connectors)
- [ ] [How is a multiplayer agent different from traditional AI tools?](https://academy.claude.com/courses/building-effective-human-agent-teams/how-multiplayer-agents-differ)
- [ ] [Claude Tag admin guide](https://academy.claude.com/tutorials/claude-tag-admin-guide)

**D8 Fleet operations**

- [ ] [Parallel sessions and subagents](https://academy.claude.com/courses/ai-native-sdlc-playbook/parallel-sessions-and-subagents)
- [ ] [Give Claude a feedback loop](https://academy.claude.com/courses/ai-native-sdlc-playbook/give-claude-a-feedback-loop)
- [ ] [AI in the PR review loop](https://academy.claude.com/courses/ai-native-sdlc-playbook/ai-in-the-pr-review-loop)
- [ ] [GitHub Actions and Code Review](https://academy.claude.com/courses/claude-code-in-action/github-actions-and-code-review)
- [ ] [Scheduled tasks and headless](https://academy.claude.com/courses/claude-code-in-action/routines-and-headless)
- [ ] [Put recurring work on a schedule](https://academy.claude.com/courses/introduction-to-claude-tag/put-recurring-work-on-a-schedule)
- [ ] [Steering long sessions](https://academy.claude.com/courses/claude-code-in-action/steering-long-sessions)
- [ ] [Governing customizations](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/governing-customizations)

Two lesson titles have a second public version for Claude Code: [Context management](https://academy.claude.com/courses/claude-code-101/context-management) and [MCP](https://academy.claude.com/courses/claude-code-101/mcp).

## Difference from your Foundations notes

- **Refusal:** the Foundations notes say "do not retry". That is still correct for the same model. For CCDV-P, also know the next step: a safety path, or a fallback to a different model.
