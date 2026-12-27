---
title: Must-Remember drill
code: MR
minutes: 30
description: 35 short recall questions for all 8 domains. Shuffled on every attempt.
shuffle: always
---
# SET PMR (must-remember drill, CCDV-P guide v1.0)

Original practice questions. They follow the domains and skills of the CCDV-P exam guide v1.0 (November 2026).

### D1 Advanced Agent Architecture and Orchestration

**PMR1.** Which type of work fits parallel subagents best? #core
- A. One tightly connected refactor
- B. A fixed sequence of three steps
- C. Broad work with independent parts
- D. A single lookup that has one answer

**PMR2.** What must survive a restart of the host for a durable agent? #core
- A. The open network connections
- B. The prompt cache of the current model
- C. The session and its checkpoints
- D. The process ID of the agent

**PMR3.** Which deployment keeps old and new agent versions active at the same time?
- A. A rainbow deployment
- B. A cold restart
- C. A shadow review
- D. A database schema migration

**PMR4.** How do you add an instruction in the middle of a session without a cache miss? #core
- A. Change the order of the tools
- B. Edit the text of the top-level `system` field
- C. Change to a different model
- D. Append a message with the role `system`

**PMR5.** Which feature loads tool definitions only when they are necessary?
- A. Streaming
- B. Compaction
- C. Tool search
- D. Context editing

**PMR6.** Which mechanism removes only old tool results?
- A. The memory tool
- B. A cache breakpoint
- C. Compaction
- D. Context editing

### D2 Production Integration, Reliability, and Knowledge Grounding

**PMR7.** Which HTTP status does a refusal have? #core
- A. 429
- B. 400
- C. 529
- D. 200

**PMR8.** What is the correct action for `stop_reason: "max_tokens"`? #core
- A. Wait for `retry-after` and send the same request
- B. Raise the output limit or continue the response
- C. Send the request to the safety path for review
- D. Use the response, because it is always complete

**PMR9.** Which pattern stops calls to a service after many failures? #core
- A. A cascade
- B. A circuit breaker
- C. A golden test set for evals
- D. A reranker

**PMR10.** Which tokens do NOT count toward the default ITPM limits?
- A. Tokens in the tool definitions without a cache
- B. Tokens after the last breakpoint
- C. Cache write tokens
- D. Cache read tokens

**PMR11.** A 429 has no `retry-after` header and reports a spend limit. What helps?
- A. A smaller `max_tokens`
- B. A longer backoff
- C. A higher spend limit
- D. A second retry loop

**PMR12.** Which search finds the exact text "TS-999" best? #core
- A. A larger chunk size
- B. Lexical search (BM25)
- C. Embedding search
- D. A longer system prompt

**PMR13.** What does a reranker do?
- A. It removes old turns from the long conversation
- B. It divides documents into smaller chunks
- C. It sorts the candidates and keeps the best ones
- D. It writes citations into the final answer

**PMR14.** What must you check before you use a fallback on a different cloud platform?
- A. That all used features exist there
- B. That the platform uses the same time zone
- C. That the logo of the platform is visible
- D. That the prompt names the platform

### D3 Observability and Production Monitoring

**PMR15.** What is a span? #core
- A. The full record of a request
- B. The target value for a service
- C. A group of similar failures
- D. One step in a trace

**PMR16.** What is the difference between an SLI and an SLO? #core
- A. The SLI is for users; the SLO is for the model
- B. The SLI is the measured value; the SLO is the target
- C. The SLI is the target; the SLO is the measured value
- D. The SLI is for cost only; the SLO is for quality only

**PMR17.** Which data should telemetry NOT contain for a customer with strict privacy rules?
- A. The full prompt text
- B. The number of tokens
- C. The stop reason
- D. The request ID

**PMR18.** Why do you keep a random sample of normal runs?
- A. To decrease the number of stored spans
- B. To have a baseline for a comparison
- C. To train the judge model
- D. To replace the error traces

### D4 Advanced Debugging and Incident Response

**PMR19.** Which step of a failed trace shows the origin? #core
- A. The first incorrect step
- B. The step with the most tokens
- C. The last incorrect step
- D. The longest step

**PMR20.** What comes first in an incident with affected customers? #core
- A. A new feature for the customers
- B. The postmortem document
- C. Mitigation, for example a rollback
- D. The search for the person at fault

**PMR21.** Where do the failing cases of an incident belong afterwards?
- A. In the system prompt
- B. In the regression suite
- C. In the tool description
- D. In the marketing report

### D5 Evaluation Engineering and Quality Assurance

**PMR22.** Which metric means "all k trials succeed"? #core
- A. pass@k
- B. pass^k
- C. k-fold
- D. top-k

**PMR23.** A judge prefers the answer that appears first. What is this called? #core
- A. Position bias
- B. Contamination
- C. Backpressure
- D. Saturation

**PMR24.** What pass rate should a regression suite have?
- A. Near 50%
- B. Near 0%
- C. Below 30%
- D. Near 100%

**PMR25.** What does "saturated" mean for an eval suite?
- A. It contains many tasks from the training set
- B. It has no human labels for its tasks
- C. It passes always and cannot show improvement
- D. It uses too many tokens for each task

### D6 Cost and Latency Optimization at Scale

**PMR26.** Which cost measure do you use to compare two models? #core
- A. The cost for each completed task
- B. The price for each input token
- C. The price for each output token
- D. The number of parameters

**PMR27.** What does streaming decrease? #core
- A. The total time to generate the full answer
- B. The time until the user sees the first text
- C. The price for each output token
- D. The number of input tokens

**PMR28.** Why does a model change in the middle of a session increase the cost?
- A. The cache belongs to one model
- B. The session starts again
- C. The rate limit doubles
- D. The new model cannot use the tools

### D7 Runtime Guardrails and Production Security

**PMR29.** Which three elements together make exfiltration possible? #core
- A. Caching, streaming, batching
- B. Public data, trusted input, internal communication
- C. Long prompts, many tools, high effort
- D. Private data, untrusted input, external communication

**PMR30.** What replaces a static API key for a CI workload? #core
- A. A shared password file
- B. A longer static key
- C. A key in the system prompt
- D. Workload identity federation

**PMR31.** Why do too many permission prompts decrease security?
- A. They change the identity of the running agent
- B. They use too many tokens of the agent's context window
- C. People stop reading them and approve all of them
- D. They stop the sandbox from starting correctly

### D8 Agent Fleet Operations for Software Delivery

**PMR32.** What isolates the file changes of parallel coding agents? #core
- A. Git worktrees
- B. Prompt caches
- C. Shared folders
- D. Longer prompts

**PMR33.** What is shadow mode for AI code review? #core
- A. It runs at night and merges the changes automatically
- B. It runs without a gate, and you compare it with human review
- C. It blocks each merge until a manager approves the finding
- D. It reviews only the code that no person can read or open

**PMR34.** What does `/goal` use to decide if the work is complete?
- A. A person must confirm the result after each of the turns
- B. A timer stops the session after a fixed number of hours
- C. A separate model checks your condition after each turn
- D. The working model decides when it has finished the work

**PMR35.** Where do you configure rules that developers must not change?
- A. In managed settings
- B. In `CLAUDE.md`
- C. In user settings
- D. In the README file

# ANSWER KEY & REASONING

**PMR1 – C.** Independent parts can run at the same time. Dependent parts need one shared context.

**PMR2 – C.** State outside the host lets the agent resume from the last checkpoint.

**PMR3 – A.** Running agents finish on their old version, and new tasks use the new version.

**PMR4 – D.** An appended message does not change the cached prefix.

**PMR5 – C.** Set `defer_loading: true` on the tools that must not load at the start.

**PMR6 – D.** Compaction replaces old turns with a summary. Context editing clears specific content.

**PMR7 – D.** Read `stop_reason`. Error handlers that check only the status do not see a refusal.

**PMR8 – B.** The output is truncated. The same request gives the same truncation.

**PMR9 – B.** After a pause, it tests the service with one call and then closes the circuit.

**PMR10 – D.** A better cache hit rate gives more input throughput.

**PMR11 – C.** Retries fail until the limit is higher or the next month starts.

**PMR12 – B.** Embeddings find meaning. Hybrid search combines both methods.

**PMR13 – C.** Use it when the correct chunk is in the candidates but not in the final top results.

**PMR14 – A.** Platforms do not have the same features.

**PMR15 – D.** A trace contains many spans, for example model calls and tool calls.

**PMR16 – B.** Example: "share of grounded answers" is the SLI, and "95% in 30 days" is the SLO.

**PMR17 – A.** Metadata is usually sufficient to debug. Content needs a reason, a mask and a short retention time.

**PMR18 – B.** Without a baseline, you cannot see what is special in the failed runs.

**PMR19 – A.** Later errors are often only a result of the first one.

**PMR20 – C.** First stop the damage. Then find the root cause.

**PMR21 – B.** The suite then finds the same problem before the next release.

**PMR22 – B.** pass@k means at least one success. In Python: `all()` and `any()`.

**PMR23 – A.** Change the order randomly, and measure the agreement with human labels again.

**PMR24 – D.** A decrease shows that something is broken. Capability evals start low.

**PMR25 – C.** Add more difficult tasks and cases from real failures.

**PMR26 – A.** A cheap model that fails often can cost more.

**PMR27 – B.** TTFT and total latency are different targets.

**PMR28 – A.** The new model must process the full prefix without a cache read.

**PMR29 – D.** Remove one of the three to close the path.

**PMR30 – D.** The workload uses short-lived tokens from its identity provider.

**PMR31 – C.** This is approval fatigue. Ask only for high-risk actions.

**PMR32 – A.** Each session has its own files and branch. Databases and ports are not isolated.

**PMR33 – B.** Calibrate first. Then decide if it can block a merge.

**PMR34 – C.** A separate check is more reliable than the opinion of the model that did the work.

**PMR35 – A.** Managed settings have priority over all other settings.
