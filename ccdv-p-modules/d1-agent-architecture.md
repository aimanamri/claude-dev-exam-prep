# CCDV-P module notes: D1 Advanced Agent Architecture and Orchestration

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

12 lessons, approximately 109 minutes. Exam weight: 17%. These are my own summaries of the lessons, read on 2026-12-27. Product names, versions and limits can change.

**The module in one line:** keep the main context small. Give isolated work to subagents, give long work to managed agents, and put repeated knowledge in skills and plugins.

## What are subagents?

- A subagent is a helper with its **own context window**. It does the work and returns only a summary.
- It starts with two items: its system prompt (from its configuration file) and a task description that the main agent writes.
- File reads, searches and tool calls stay in the subagent. Claude Code saves them in a separate transcript file.
- **Trade-off:** the main conversation stays clean, but it cannot see how the subagent got the answer.

| Built-in subagent | Use |
|---|---|
| General purpose | Work with many steps that needs both research and action |
| Explore | Fast search in a codebase |
| Plan | Research in plan mode, before Claude shows the plan |

- You can also write custom subagents, for example a reviewer or a test writer.
- *Python comparison:* a subagent is like a function call. The local variables disappear, and only the `return` value goes to the caller.

**Exam trap:** the main benefit is context isolation. A subagent does not know more than the main agent.

**Lesson:** [What are subagents?](https://academy.claude.com/courses/introduction-to-subagents/what-are-subagents)

## Designing effective subagents

Four design decisions make a subagent focused:

| Decision | Why |
|---|---|
| **Description** | It has two jobs. It tells the main agent *when* to start the subagent, and it shapes the *task prompt* that the main agent writes |
| **Output format** | It gives a stop point. Without it, a subagent runs too long. This is the most important improvement |
| **Obstacles section** | The subagent reports workarounds, special flags and environment problems. Without it, the main agent must find them again |
| **Tool limits** | They prevent side effects and make the role clear |

- To get a better task prompt, put the instruction in the description. Example: say that the caller must name the exact files to review.
- The name and description of each subagent are in the context of the main agent. The body of the file is not. Thus, a trigger problem is a description problem.

| Type of subagent | Tools |
|---|---|
| Research | `Glob`, `Grep`, `Read` |
| Code reviewer | The read tools and `Bash` (for `git diff`). No `Edit`, no `Write` |
| Code changer | `Edit` and `Write` also |

Example, `.claude/agents/diff-reviewer.md`:

```markdown
---
name: diff-reviewer
description: Reviews a code change. Name the exact files and the base commit in the task.
tools: Bash, Glob, Grep, Read
---
Review only the files in the task. Do not change files.
Return these sections, then stop:
1. Verdict: ready or not ready
2. Must fix: file, line, reason
3. Can wait
4. Obstacles: setup problems, special flags, workarounds
```

**Lesson:** [Designing effective subagents](https://academy.claude.com/courses/introduction-to-subagents/designing-effective-subagents)

## Using subagents effectively

**Decision rule:** ask if the intermediate work matters to the main conversation. If it does not matter, delegate. If you must see each step and react, keep the work in the main conversation.

| Use a subagent | Do not use a subagent |
|---|---|
| Research in many files, when you need one answer | "You are a Python expert" roles. Claude already has this knowledge |
| Code review. New eyes find more, because the reviewer did not write the code | Pipelines where each step needs the discoveries of the last step, for example reproduce → debug → fix |
| Work that needs a different system prompt, for example marketing text or styles | A test runner. It hides the full output that you need to debug |

- In a dependent pipeline, information is lost at each handoff.
- The lesson says that the test-runner pattern had the worst results of all tested configurations.

**Exam trap:** "more agents" is not automatically better. Look for the dependency between the steps.

**Lesson:** [Using subagents effectively](https://academy.claude.com/courses/introduction-to-subagents/using-subagents-effectively)

## What is tool use?

- A tool is a function that you describe to Claude. **Claude asks for the call. Your code runs it.**
- A definition has a `name`, a `description` and an `input_schema` (JSON Schema). You send it in the `tools` list.
- A vague description is the most frequent cause of a wrong or missing tool call.

**The loop**
1. Send the messages and the tools.
2. If `stop_reason` is `"tool_use"`, run each `tool_use` block.
3. Append Claude's response as an `assistant` message.
4. Append a `user` message with one `tool_result` for each call. Match them with `tool_use_id`.
5. Send again. Stop when `stop_reason` is not `"tool_use"`.

```python
def answer_tool_calls(response, handlers: dict) -> list[dict]:
    """Return one tool_result block for each tool_use block."""
    return [
        {"type": "tool_result", "tool_use_id": b.id, "content": handlers[b.name](**b.input)}
        for b in response.content
        if b.type == "tool_use"
    ]
```

- To add a tool, add one definition and one handler. The loop does not change.
- **Tool runner** (beta in the SDKs): it runs the loop for you. You give a function with its schema. In TypeScript the helper is `betaZodTool()` and the call is `client.beta.messages.toolRunner()`.
- Real tools are thin wrappers around functions that you already have.

| You want | Use |
|---|---|
| Full control of each step | Manual loop |
| Less code, same process | Tool runner |
| No loop and no sandbox to operate | Managed agents |

**Lesson:** [What is tool use?](https://academy.claude.com/courses/claude-platform-101/what-is-tool-use)

## What are managed agents?

Claude Managed Agents is a set of APIs. Anthropic hosts the agent loop and runs it in an isolated container with files, `bash` and web search.

| Building block | What it gives |
|---|---|
| Agent | The definition: model, instructions, tools |
| Environment | The sandbox: packages and network rules |
| Session | One run. Many sessions can run at the same time, each in its own container |
| Custom tools | Your backend runs the call and returns the result to the session |
| MCP | Connections to other services |
| Memory store | Read before the work, written after the work. A later run can compare with the last run |
| Outcomes | A rubric. A **separate grader in its own context** checks the result, and Claude corrects it |
| Multi-agent coordination | A coordinator gives work to specialists. They have separate contexts and a shared file system |
| Permission policy | A sensitive action waits for a person |

**Three patterns from the lesson**
- *Ticket board:* a moved ticket starts a session. The rubric defines "done".
- *Weekly research:* memory lets the report show what changed, not the same data again.
- *Incident response:* a coordinator and specialists, then a person approves the message.

**Exam trap:** the grader is not the same context as the worker. A worker that grades its own output has a bias to accept it.

**Lesson:** [What are managed agents?](https://academy.claude.com/courses/claude-platform-101/what-are-managed-agents)

## Building your first managed agent

**Order:** agent → environment → session → events.

| Object | Lifetime |
|---|---|
| Agent | Reusable. Create it one time |
| Environment | Reusable. Each session gets its own sandbox |
| Session | One run |
| Events | All input and output. There is no `while` loop in your code |

- The bundled tools come from `{"type": "agent_toolset_20260401", "default_config": {"enabled": True}}`.
- **Network:** with `"limited"`, the sandbox reaches only the hosts in `allowed_hosts`. Use `"unrestricted"` only if you cannot list the hosts.
- **Open the event stream first. Then send the first message.** The stream does not send events that occurred before it opened.

```python
with client.beta.sessions.events.stream(session_id=session.id) as stream:
    client.beta.sessions.events.send(
        session_id=session.id,
        events=[{"type": "user.message", "content": [{"type": "text", "text": task}]}],
    )
    for event in stream:
        if event.type == "session.status_idle":
            print("stopped:", event.stop_reason.type)
            break
```

| Event | Meaning |
|---|---|
| `agent.message` | Text from Claude |
| `agent.tool_use` | The tool that Claude selected |
| `session.status_idle` | The agent stopped. Read `stop_reason.type` |

- `end_turn`: the turn is finished, or you interrupted it. `requires_action`: a tool call waits for your answer. **Idle does not always mean done.**
- **After a lost connection:** open a new stream, list the past events, and skip the events that you already have. The server keeps the history.
- Use managed agents for long work with files and state. Use a manual loop if you must control each step.

**Lesson:** [Building your first managed agent](https://academy.claude.com/courses/claude-platform-101/building-your-first-managed-agent)

## Context management

Context is all that Claude sees on one turn: system prompt, messages, tool definitions, tool results, files, skills and thinking blocks. You pay for it on each request. If the window is full, the request fails.

| Pattern | Problem that it solves | Where |
|---|---|---|
| **Just-in-time context** | Too much data at the start. Load it with a tool when it is necessary | Your design. No API feature |
| **Server-side compaction** | A conversation that is too long. Old turns become one summary | API |
| **Prompt caching** | The cost of a prefix that repeats | API |
| **Memory tool** | State that must stay after the session | API tool, **your** storage |

- Compaction: beta header `compact-2026-01-12`, and `context_management={"edits": [{"type": "compact_20260112"}]}`.
- `max_tokens` also limits the **summary**. If it is too low, the summary is cut without an error, and it still replaces the old turns. The lesson uses 16,000.
- Memory tool: Claude asks to read and write files in a memory directory. Your code does the storage. The API adds an instruction to look at the memory first.
- Production systems use the four patterns together. Managed agents have caching and compaction on by default.

**Exam trap:** match the pattern to the failure. Cost of repeated input → caching. Full window → compaction. Lost state between sessions → memory.

**Lesson:** [Context management](https://academy.claude.com/courses/claude-platform-101/context-management)

## How context affects Claude's performance and cost

**Where an answer comes from**
1. **Parametric memory:** facts in the model weights, from training. They can be old or incorrect.
2. **The conversation:** the text that is in the context.
3. **A lookup:** a search, a file or a tool.

Most wrong answers come from context that is missing, incorrect or low quality.

**What fills the context**
- A flagship model can have a window of up to 1 million tokens.
- The system prompt, tool definitions and memory come before your first word. In the lesson's example of 1,000 tokens, the user's question is only 28 tokens. The numbers are an illustration.
- "Context stuffing" is to paste all the material. It works for small material, but the limits and the cost apply.

**Cost grows with each turn.** The full conversation goes to the model again on each turn. A short question at the end of a long chat costs more than the same question in a new chat.

**Compaction** has three steps: the application holds your message near the limit, Claude writes a summary, and the summary replaces the history. Details can disappear.

**Written memory** keeps facts between conversations. In Claude Code, this is `CLAUDE.md`.

| Put in memory | Look up each time |
|---|---|
| Stable facts: the project, preferences, who does what | Facts that change: counts, prices, exact quotes |

**Effort changes the context too.** With higher effort, Claude searches and checks more, and the context becomes larger. With lower effort, it answers more directly.

**Exam trap:** if a long chat is slow and expensive, a new chat with a short written summary is frequently better than a larger window.

**Lesson:** this lesson is on the [prep page](https://anthropic-partners.skilljar.com/path/claude-certified-developer-professional) (sign-in necessary). I found no public copy.

## Sharing skills

| Method | Reach | Use for |
|---|---|---|
| `.claude/skills` in the repository | Each person who clones it. Updates come with `git pull` | Team standards and project workflows |
| Plugin in a marketplace | Many repositories | Skills that are not specific to one project |
| Managed settings | The full organization | Rules that **must** apply: security and compliance |

- **Priority:** a managed skill overrides a personal or project skill with the same name. A plugin skill has a namespace (`/plugin-name:skill-name`), so there is no conflict.
- `strictKnownMarketplaces` in managed settings limits the marketplaces that people can use.

**Skills and subagents**
- A subagent starts with a new context. It does not see skills that you **already invoked**. A fork is the exception, because it copies the conversation.
- If the subagent has the `Skill` tool, it can find and invoke skills.
- The `skills` field in a custom subagent **preloads** the full text of the skills at the start. It is not a limit on other skills.
- Built-in subagents (Explore, Plan) do not preload skills.
- If you give a `tools` list, keep `Skill` in it.

```yaml
name: api-reviewer
description: Reviews changes to public endpoints.
tools: Bash, Glob, Grep, Read, Skill
skills: secure-api-review
```

**Exam trap:** the lesson corrects its own video. Older text says that built-in subagents cannot use skills. The correct statement is that they do not *preload* them.

**Lesson:** [Sharing skills](https://academy.claude.com/courses/introduction-to-agent-skills/sharing-skills)

## Validating skills for plugins

- You know how to avoid the weak points of your own skill. Other people do not. Test it before you share it.
- `skill-creator` makes two or more realistic prompts. It runs each prompt **with** and **without** the skill.
- The version without the skill is the **baseline**. The question is not "is this good?" but "is this better than Claude alone?"

**Loop**
1. Compare each pair.
2. Give specific feedback. "The summary is missing" is useful. "Not good" is not useful.
3. Change **one thing**.
4. Run the same prompts again.

- One or two rounds are usually sufficient.
- **Ready to share:** the important cases are clearly better than the baseline, and you wrote down the cases that the skill does not cover. A perfect score is not necessary.

**Lesson:** [Validating skills for plugins](https://academy.claude.com/courses/introduction-to-claude-cowork/validating-skills-for-plugins)

## Skills as institutional knowledge

- Write a skill for knowledge that must be applied the same way each time and that one person owns: a security standard, an API rule, a brand rule.
- Start with **one** rule that people apply inconsistently today.
- The frontmatter says when the skill starts. The body says what to do.
- Test the trigger: use different words for the same task. The skill must load for all of them.
- When the policy changes, change the skill. The policy owner approves the change.
- For a plugin, release a new version. Auto-update is **off by default** for a marketplace that you host.

**Advisory or deterministic**

| Control | Type | Result |
|---|---|---|
| Skill | Advisory | Violations become rare |
| Hook | Deterministic | It runs on each matching action |
| Required check on the pull request | Deterministic | It finds what the hook did not see |

- A `PostToolUse` hook cannot undo an edit. Exit code 2 shows the message to Claude, and Claude corrects the file.
- An `Edit|Write` hook does not see a file change from a shell command. Thus, run the same script in CI.
- Keep build hooks fast, and check only the changed file. Put the full test suite at the commit or the pull request.

| Metric | Meaning |
|---|---|
| Leading: time from the policy approval to the merged skill change | Speed of the update |
| Lagging: review findings that cite the policy | It must go near zero. If not, the skill does not start or its text is out of date |

**Lesson:** [Skills as institutional knowledge](https://academy.claude.com/courses/ai-native-sdlc-playbook/skills-as-institutional-knowledge)

## Plugins

- A plugin is one package with skills, subagents, hooks and MCP server configurations. One version, one installation.
- Add a team marketplace: `/plugin marketplace add your-org/claude-plugins`. Then install: `/plugin install <plugin>@<marketplace>`.
- **Examine the source first.** Plugin code has the same privileges as you. Look at `hooks/hooks.json`, `.mcp.json`, `bin/` and `plugin.json`. "Listed in a marketplace" does not mean "safe".

| Component | Behavior with your own setup |
|---|---|
| Hooks | They **add up**. Your hook and the plugin hook both run |
| Skills, agents, commands | They have the plugin name as a namespace. No conflict |
| A mod (a plugin with code inside Claude Code) | It can stop your hook, or approve a call that your hook blocked |

**Make your own plugin**
1. Copy the parts of `.claude` into the plugin folder: `skills/`, `agents/`, `.mcp.json`.
2. Move the `hooks` object from `settings.json` to `hooks/hooks.json`. Copy the scripts also.
3. In hook commands, change `${CLAUDE_PROJECT_DIR}/.claude/hooks/` to `${CLAUDE_PLUGIN_ROOT}/hooks/`.
4. Test it for one session: `claude --plugin-dir ./my-plugin`.
5. After the team installs it, remove the originals. If you do not, each hook runs two times.

- The manifest `.claude-plugin/plugin.json` is optional. If you have one, `name` is the only necessary field.
- Cloud sessions do not load plugins that you installed yourself. Keep a security hook in the repository also.

**Lesson:** [Plugins](https://academy.claude.com/courses/claude-code-in-action/plugins)

## Recall questions

Say the answer aloud. Then open the next section.

1. What are the two jobs of a subagent description?
2. Which single change most improves a subagent that runs too long?
3. Name three cases where you must not use a subagent.
4. Who runs a client tool: Claude or your code?
5. Why do you open the event stream before you send the first message?
6. An event says `session.status_idle` with `requires_action`. Is the work finished?
7. Compaction gives an incomplete summary with no error. Which parameter do you check?
8. Which context pattern solves lost state between sessions?
9. What does the `skills` field in a subagent file do?
10. What do you compare a skill with, to know if it helps?
11. Why does a policy skill also need a hook?
12. You moved your hooks to a plugin, and now each hook runs two times. Why?

## Answers

1. It decides when the subagent starts, and it shapes the task prompt.
2. An output format, because it gives a stop point.
3. An "expert" role, a pipeline with dependent steps, and a test runner.
4. Your code. Claude only asks for the call.
5. The stream sends only events that occur after it opens.
6. No. A tool call waits for your answer.
7. `max_tokens`. It also limits the summary.
8. The memory tool, with your own storage.
9. It preloads the full text of the listed skills. It does not limit other skills.
10. The same prompt without the skill (the baseline).
11. A skill is advisory. A hook always runs on a matching action.
12. The original hooks are still in `settings.json`.
