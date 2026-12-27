# CCDV-P module notes: D6 Cost and Latency Optimization at Scale

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

6 lessons, approximately 58 minutes. Exam weight: 8%. These are my own summaries of the lessons, read on 2026-12-27. Product names, prices and limits can change.

**The module in one line:** measure where the tokens and the seconds go. Then select the feature that removes that part.

| Problem | Feature |
|---|---|
| The user sees nothing while Claude works | Streaming |
| Independent tool calls run one after another | Parallel tool calls |
| The same prefix goes out on each request | Prompt caching |
| Large tool results fill the context | Programmatic tool calling |
| Too much or too little work for the task | Effort level |
| The model does not have the ability | A different model |

## Streaming tool calls

- Streaming does not make the total time shorter. It shows progress sooner.
- Change `client.messages.create(...)` to `client.messages.stream(...)`. The response arrives as events.

| Event | Content |
|---|---|
| `content_block_start` | The block opens. For a tool call, the **tool name** is here |
| `content_block_delta` | Parts of the input, as `input_json_delta` with `partial_json` |
| `content_block_stop` | The block is complete |

- Show a status as soon as the block opens. Map each tool name to words that the user knows.
- One piece of `partial_json` is **not** valid JSON. Do not parse it alone.
- `stream.get_final_message()` returns the same type of object as `create()`. The rest of the tool loop does not change.

```python
STATUS = {"lookup_project_status": "Looking up project..."}

with client.messages.stream(model=MODEL, max_tokens=1024, tools=TOOLS, messages=messages) as stream:
    for event in stream:
        if event.type == "content_block_start" and event.content_block.type == "tool_use":
            show_status(STATUS.get(event.content_block.name, "Working..."))
    response = stream.get_final_message()
```

- *Python comparison:* `create()` is like `list(rows)`. `stream()` is like a loop over the generator.

**Lesson:** [Streaming tool calls: No more frozen spinners](https://academy.claude.com/courses/tool-use-with-the-messages-api/streaming-tool-calls)

## Parallel tool calling

- By default, Claude can put more than one `tool_use` block in one response when the calls do not depend on each other.
- Your loop must run **all** of them, and return **one `tool_result` for each**. If one result is missing, the API rejects the next request.
- **Put all results in one `user` message.** If you send a separate message for each result, Claude makes fewer parallel calls later.
- In the lesson, a check with three lookups went from 19.9 s to 10.8 s.

| Tool calls | Run them |
|---|---|
| Read-only and independent | At the same time |
| They change data, or the order matters | One after another |

**One failure must not stop the others.** Return the error as a result with `is_error: true`. Say what went wrong and what to try next.

```python
from concurrent.futures import ThreadPoolExecutor


def run_tool(call) -> dict:
    """Run one tool call. Return an error result, not an exception."""
    result = {"type": "tool_result", "tool_use_id": call.id}
    try:
        result["content"] = HANDLERS[call.name](**call.input)
    except Exception as exc:
        result |= {"content": f"{call.name} failed: {exc}", "is_error": True}
    return result


def run_all(response) -> dict:
    """Return one user message with all the results."""
    calls = [b for b in response.content if b.type == "tool_use"]
    with ThreadPoolExecutor() as pool:
        return {"role": "user", "content": list(pool.map(run_tool, calls))}
```

- Threads are sufficient here, because the tools wait for a network. The Python GIL is not a problem for this type of work.

**Lesson:** [Parallel tool calling: Cut the latency](https://academy.claude.com/courses/tool-use-with-the-messages-api/parallel-tool-calling)

## Cut the cost of tool-heavy workflows

**Why the cost grows:** each request sends the tool definitions, the system prompt, the question and **all earlier tool results** again. In the lesson, request 1 had 606 input tokens and request 37 had 47,905.

**Step 1: measure.** Print `usage.input_tokens` for each response. Find the part that grows.

**Step 2: cache the part that repeats**
- Put `cache_control: {"type": "ephemeral"}` on the **last** tool. The full tool list becomes the cached prefix.
- You can also put one `cache_control` at the top level of the request. Then the API sets the cache point.

| Fact (Claude Sonnet 5 in the lesson) | Value |
|---|---|
| Cache read | 0.1 × the input price |
| Cache write, 5 minutes | 1.25 × |
| Cache write, 1 hour (`"ttl": "1h"`) | 2 × |
| Minimum prefix | 1,024 tokens. A shorter prefix is not cached, and there is **no error** |

- Other models can have a different read price: 0.05× on Opus 5.5 and 5.6 and Sonnet 5.5 and 5.6, and 0.025× on Fable 5.1 and 5.2 ([prices](https://platform.claude.com/docs/en/build-with-claude/prompt-caching), read on 2026-12-28).
- Each use renews the 5 minutes.
- A change to any tool definition makes the full cache invalid.
- With caching, total input = `input_tokens` + `cache_read_input_tokens` + `cache_creation_input_tokens`.

**Step 3: keep large results out of the context.** With **programmatic tool calling**, Claude writes a script that calls your tools in a container. Only the text that the script prints goes to Claude.

| Run (same question, same model) | Requests | Tool calls | Input tokens | Token cost |
|---|:-:|:-:|:-:|:-:|
| Usual loop | 42 | 41 | 1,124,799 | $2.29 |
| Programmatic tool calling | 3 | 41 | 28,486 | $0.0667 |

The number of tool calls is the same. The number of tokens that Claude reads is not. Code execution time has a separate charge.

**Setup**
1. Add the code execution tool: `{"type": "code_execution_20260120", "name": "code_execution"}`.
2. Add `"allowed_callers": ["code_execution_20260120"]` to each tool that the script can call.
3. Send the container ID (`response.container.id`) with the next request.
4. Describe the **format of the result** in the tool description. The script must parse it.

**Limits (October 2026 in the lesson):** no tools with `strict: true`, no `disable_parallel_tool_use`, no forced call with `tool_choice`, and no Claude Haiku 4.5.

| Good fit | Bad fit |
|---|---|
| Many independent lookups, then a filter or a total | Claude must think about each result before the next call |

- *SQL comparison:* it is `SELECT ... WHERE utilization < 0.7` on the server, not `SELECT *` and a filter in the client.

**Exam trap:** if `cache_read_input_tokens` is 0, look for a short prefix or a prefix that changes. There is no error message.

**Lesson:** [Cut the cost of tool-heavy workflows](https://academy.claude.com/courses/tool-use-with-the-messages-api/cut-the-cost-of-tool-heavy-workflows)

## Choosing the right model

**If you are not sure, start with Opus.** It shows what a good answer looks like. Then try a less expensive model and compare.

| Model | Start here for |
|---|---|
| Claude Haiku | Simple tasks in high volume: classification, extraction, routing |
| Claude Sonnet | Small tasks with a clear definition |
| Claude Opus | Most tasks, and complex tasks |
| Claude Fable | The most difficult work, which can take hours |

- **Look at the complexity first, then the volume.** A trip planner with thousands of requests each day is still a complex task. Start with Opus.
- An error on a complex task can cost more than the tokens that you save.

**Order of changes**
1. Test on real examples with known answers.
2. Change the **effort**.
3. If this is not sufficient, change the **model**.
4. Test the same examples again after each change.

**Exam trap:** "high volume" alone does not mean Haiku.

**Lesson:** [Choosing the right model](https://academy.claude.com/courses/claude-platform-101/choosing-the-right-model)

## What is thinking?

- With extended thinking, Claude reasons before it answers.
- On Claude Opus 5, thinking is **adaptive** and on by default. Claude decides when to think and how much. There is no token budget to set.
- The thinking text is hidden by default. To get a **summary**, set `thinking={"type": "adaptive", "display": "summarized"}`.
- Control the depth with `output_config={"effort": "high"}`. The levels are `low`, `medium`, `high` (the default), `xhigh` and `max`. Effort is **not** a field of `thinking`.
- In a tool loop, send Claude's response back **without changes**, with the thinking blocks.

| Thinking helps | Thinking does not help |
|---|---|
| Math, logic with many steps, debugging | Simple classification or extraction |
| Rules, trade-offs, comparison of options | Standard text from a template |

**Lesson:** [What is thinking?](https://academy.claude.com/courses/claude-platform-101/what-is-thinking)

## Choosing the right effort level in Claude Code

**Effort changes how much the model works. It does not change what the model knows.**

| Sign | Cause | Action |
|---|---|---|
| Stops early, work is not finished | Effort too low | One level up |
| Slow, many tokens, does more than you asked | Effort too high | One level down |
| Tries fully, but the answer is still wrong | The model is not capable enough | Change the model, then start again at the default effort |

- Start at the default. Change **one level** at a time.
- The same level name does not mean the same quantity of work on a different model.
- When a new model arrives, test your usual tasks at a lower effort.

**Where you set it**

| Method | Scope |
|---|---|
| `claude --effort low` | This session only |
| `/effort`, or the slider in `/model` | This session and later sessions |
| `effortLevel` in the project settings | New sessions in the project. Accepts `low` to `xhigh` |
| `CLAUDE_CODE_EFFORT_LEVEL` | Environment variable |
| `effort` in a skill or subagent file | Only while it runs |

- `max` is for one session only, unless you set it with the environment variable.
- `/effort auto` goes back to the default of the model.
- An administrator can set a maximum for each model. A higher request then runs at the maximum.
- Ultracode is not an effort level. It is a setting that starts workflows with many agents.
- Compare levels with `/usage` in **separate** sessions. It shows only the current session.

**Exam trap:** low effort is not always less expensive. If the work stops early, the second prompt can cost more.

**Lesson:** [Choosing the right effort level in Claude Code](https://academy.claude.com/tutorials/choosing-the-right-effort-level-in-claude-code)

## Recall questions

1. Which event contains the tool name in a stream?
2. Does streaming decrease the total time?
3. Claude asked for three tools. How many messages with results do you send?
4. One of three parallel calls fails. What do you return?
5. Why does request 37 of an agent cost much more than request 1?
6. Where do you put `cache_control` to cache all the tools?
7. What occurs when the prefix is shorter than the minimum?
8. When is programmatic tool calling a bad fit?
9. Which do you change first: effort or model?
10. Where does the `effort` parameter go in an API request?
11. You move to a more capable model. Which effort level do you start with?

## Answers

1. `content_block_start`.
2. No. The user sees progress sooner.
3. One `user` message with three `tool_result` blocks.
4. Three results. The failed one has `is_error: true` and a useful message.
5. It sends all earlier tool results again.
6. On the last tool in the list.
7. Nothing is cached, and there is no error.
8. When Claude must reason about each result before the next call.
9. Effort.
10. In `output_config`.
11. The default level.
