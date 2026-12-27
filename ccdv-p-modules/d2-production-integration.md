# CCDV-P module notes: D2 Production Integration, Reliability, and Knowledge Grounding

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

2 lessons, approximately 13 minutes. Exam weight: 20%. These are my own summaries of the lessons, read on 2026-12-27. Product names, versions and limits can change.

**The module in one line:** ground answers in sources that you trust, and let an agent work in the pipeline up to the production gate, but not through it.

**Important:** this domain has the largest weight, but its module has only 2 lessons. The lessons do not teach retries, fallbacks, retrieval or model migration. For these subjects, read D2 in the [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|blueprint notes]].

## Web search: answers from the sites you trust

Web search is a **server tool**. Anthropic runs it. You add one entry to `tools`. You do not write a handler, and you do not send a `tool_result`.

```python
TOOLS = [
    {
        "type": "web_search_20260209",
        "name": "web_search",
        "allowed_domains": ["csagroup.org", "ontario.ca"],
    }
]
```

| Setting or field | What it does |
|---|---|
| `type` | The tool version. Copy the current value from the tool reference |
| `name` | Always `web_search` |
| `allowed_domains` | Limits the results to these sites. Write the domain without `https://`. Subdomains are included |
| `allowed_callers: ["direct"]` | Turns off dynamic filtering |

**Read the response**
- The answer can be in **more than one** text block, with searches between them. Join all the text blocks.
- Each search adds a `web_search_tool_result` block with the title and URL of each result.
- If `stop_reason` is `pause_turn`, the turn is not finished. Append the response as an `assistant` message, keep the same tools, and send again.

**Dynamic filtering or direct calls**

| | Dynamic filtering | Direct calls |
|---|---|---|
| Default | On, for Claude 4.6 and later with version `20260209` and later | Off |
| How | Claude runs code that keeps only the relevant results | All results go into the context |
| Tokens | Fewer | More |
| Citations | The lesson: not returned at this time. The API documentation: always on | Returned |

- A list of pages that the search found does **not** show which page supports which statement. Citations do.
- If you show the answer to users, you must show the citations. Check your own response. If it has no citations, set `allowed_callers` to `["direct"]`.
- **The sources do not agree** (read on 2026-12-28). The lesson tells you to select filtering or citations. The [API documentation](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool) says that citations are always on for web search. I did not test this with the API.

**Limits**
- You pay for each search, plus the tokens.
- Some cloud platforms do not have web search.
- `allowed_domains` improves the quality of the source. It does not prove that the answer is correct.

**Exam trap:** "the user must be able to check each claim" means citations, not a longer list of URLs.

**Lesson:** [Web search: Answers from the sites you trust](https://academy.claude.com/courses/tool-use-with-the-messages-api/web-search)

## CI/CD integration and deployment

**Principle:** the agent can do all the work up to the production gate. It cannot open the gate.

**Build it in this order**
1. **Read-only steps.** Use `claude -p` to find the cause of a failed build, describe a flaky test, or write a changelog draft.
2. **Write steps behind the existing gates.** Each change arrives as a pull request. The agent cannot push to `main`.
3. **Sandbox.** Run each job in a container with a network policy and short-life tokens. Do not give it production credentials.
4. **Deployment as MCP tools.** `release`, `status` and `rollback` become an allowlist, not a shell script with credentials.
5. **More autonomy in lower environments** (see the table).
6. **Practice the rollback.** It must be one command, and you must run it regularly in staging.

| Environment | `release` | Who approves |
|---|---|---|
| Development | The hook allows it | No person |
| Staging | The hook asks. From the pipeline on `main`, it allows | The engineer, or the approved merge |
| Production | Not on the allowlist. Only the hook can allow it, with an approved change ticket | The release manager |

**Why one MCP server for each environment?** A permission rule names the server and the tool, but not the arguments. With one shared server, a rule cannot see the difference between staging and production.

**Unattended job**

```bash
claude -p "Release version $GIT_SHA to staging, then call status. If the 5xx rate is more than 1%, roll back." \
  --allowedTools "mcp__deploy-staging__release,mcp__deploy-staging__status,mcp__deploy-staging__rollback" \
  --permission-mode dontAsk
```

- `dontAsk` denies each call that would show a prompt. The job never waits for a person.
- In `dontAsk`, a `PreToolUse` hook can still approve a call. Thus, if production `release` is not on the allowlist, the hook is the only path. If the hook does not run, the release is denied. This is **fail closed**.
- Production `rollback` stays on the allowlist, because people approved this runbook before the incident.
- Give the job only the token of its own environment.
- Claude Code waits 60 seconds for an HTTP MCP server to start its response. If `status` waits longer, set a larger `timeout` (in milliseconds) for the server.

**Managed settings can change the job**

| Managed setting | Effect on the pipeline |
|---|---|
| `allowManagedHooksOnly` | The hook must be in the managed settings |
| `allowManagedMcpServersOnly` | The server must be on the managed allowlist |
| `allowManagedPermissionRulesOnly` | `--allowedTools` is ignored. Put the rules in the managed settings |

| Metric | Example |
|---|---|
| Leading | The part of pipeline failures that get triage without a page to a person |
| Lagging | DORA measures |

**Exam trap:** a prompt that says "do not deploy to production" is not a control. A missing token, a missing tool and a hook are controls.

**Lesson:** [CI/CD integration and deployment](https://academy.claude.com/courses/ai-native-sdlc-playbook/ci-cd-integration-and-deployment)

## Recall questions

1. Do you write a handler for web search?
2. The response has three text blocks. What do you show to the user?
3. `stop_reason` is `pause_turn`. What do you send?
4. You need citations, but the response has none. What is the cause, and what do you change?
5. What is the format of an entry in `allowed_domains`?
6. Which pipeline steps do you give to Claude first?
7. Why does each environment have its own MCP server?
8. What does `dontAsk` do with a call that is not pre-approved?
9. Production `release` is not on the allowlist. How can a release occur?
10. Why is production `rollback` on the allowlist?

## Answers

1. No. It is a server tool.
2. All three, joined.
3. The response content as an `assistant` message, with the same tools.
4. The lesson's answer: dynamic filtering is on. Set `allowed_callers` to `["direct"]`. The API documentation says that citations are always on, so check your own response.
5. A domain without `https://`, for example `ontario.ca`.
6. Read-only steps that need judgment, for example triage of a failed build.
7. A permission rule sees the server and tool names, not the arguments.
8. It denies the call and continues.
9. Only if the `PreToolUse` hook allows it, after it checks the change ticket.
10. It is a runbook that people approved in advance, and it must be fast.
