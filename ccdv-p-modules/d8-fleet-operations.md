# CCDV-P module notes: D8 Agent Fleet Operations for Software Delivery

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

8 lessons, approximately 52 minutes. Exam weight: 10%. These are my own summaries of the lessons, read on 2026-12-27. Product names, versions and limits can change.

**The module in one line:** run more agents only while people can still review the output. Each agent needs isolation, a way to check its own work, and a gate that it cannot open.

## Parallel sessions and subagents

| | Parallel session | Subagent |
|---|---|---|
| What it is | A full Claude Code instance | A helper **inside** one session |
| Isolation | Its own worktree, branch and context | Its own context and tool limits |
| Use for | A separate task | A job that repeats: verify, simplify, research |

- **Split the work by files.** Tasks that change the same files go in one session, one after another.
- Start a session in a worktree: `claude --worktree feature-auth`.
- By default, a new worktree starts from the default branch of the remote. A plan that you did not merge is not there. To start from your current commit, set `worktree.baseRef` to `"head"`.
- **Start with two or three sessions.** The limit is the number of changes that one person can review correctly, not the number of agents.
- Commit the subagent files in `.claude/agents/`, so that the team shares them.
- A verifier subagent reports only. It does not correct the code.

| Metric | Example |
|---|---|
| Leading | Sessions for each engineer while the review quality stays the same |
| Lagging | Merged changes for each engineer, **together with** the rework rate |

**Exam trap:** more merged changes with more rework is not an improvement.

**Lesson:** [Parallel sessions and subagents](https://academy.claude.com/courses/ai-native-sdlc-playbook/parallel-sessions-and-subagents)

## Give Claude a feedback loop

**Idea:** Claude must be able to check its work before a person sees it. If not, the person is the only check, and becomes the bottleneck.

**Steps**
1. Make one command for each check, for example `make test`. It must exit with a non-zero code on failure.
2. Write the commands in `CLAUDE.md`, with an example of good output.
3. Give a goal that you can measure: "the endpoint returns 200 with the new field".
4. For a bug: write the failing test **first**, confirm that it fails for the correct reason, and commit it. Then ask for the correction, and do not permit changes to the test.
5. For a UI: give Claude a browser or a screenshot tool and the design. Two or three rounds are usual.
6. Make the check a part of "done": run it and show the output.
7. **Protect the check.** An agent that corrects code must not be able to make the test weaker.

- A hook that blocks edits to test files does not see shell commands. Thus, look at the diff for test changes also.

| | Feedback loop | Verifier subagent |
|---|---|---|
| When | During the task, many times | One time, at the end |
| Context | Same as the author | New, without the assumptions of the author |

**Exam trap:** the evidence is the real output of the tool, not a sentence from Claude.

**Lesson:** [Give Claude a feedback loop](https://academy.claude.com/courses/ai-native-sdlc-playbook/give-claude-a-feedback-loop)

## AI in the PR review loop

- Claude reviews **all** pull requests with the same passes. People look at intent and risk.
- Findings do not approve and do not block. A code owner must approve.

**`REVIEW.md` in the repository root sets the policy**

| Part | Content |
|---|---|
| Passes | Bugs, security, and compliance with the specification and the plan |
| Severity | "Important" = breaks behavior, leaks data or breaks a policy. Style is a "nit" |
| Limit | A maximum number of nits |
| Skip | Generated files, and all that CI already checks |

- If the review reads the plan (`plan.md`), it can find a change that looks correct in the diff but does not agree with the plan.
- **Second time for the same mistake → write the rule in `CLAUDE.md`.** The review reads this file, so the next pull request gets the check.
- Rate the findings and adjust the policy one time each month.

**Branch protection that keeps the duties separate**
- Require a review from **code owners**, not only a number of approvals. GitHub can count the approval of a bot.
- Give each path an owner, and make sure that owners are people.
- Dismiss approvals after a new commit. Turn off bypass.
- Keep the credentials of code owners away from agents.

| Metric | Example |
|---|---|
| Leading | Time to the first review |
| Lagging | Defects found before the merge compared with defects in production |

**Lesson:** [AI in the PR review loop](https://academy.claude.com/courses/ai-native-sdlc-playbook/ai-in-the-pr-review-loop)

## GitHub Actions and Code Review

| | Code Review (managed) | GitHub Action |
|---|---|---|
| Does | Comments on pull requests | Any job that you write |
| Setup by | Owner of the Claude organization | Repository administrator |
| Needs | Team or Enterprise plan | A sign-in, for example an API key |
| You maintain | Nothing | A workflow file |

**Code Review**
- More than one agent examines the diff against the full codebase. Duplicates are removed, and findings get a severity.
- It does not approve, block or push.
- Timing: each push (the most expensive), one time when the pull request opens, or only for `@claude review`.
- `/code-review` runs a review in your terminal. `--fix` applies the findings.

**GitHub Action** (`anthropics/claude-code-action@v1`)
- **No `prompt`:** it waits for a mention of `@claude`. **With `prompt`:** it runs when the event occurs, for example on a schedule.
- `/install-github-app` does the setup.

**Limit each run with `claude_args`**

| Argument | Effect |
|---|---|
| `--max-turns` | A limit for the loop. If the run goes over it, the run **fails** |
| `--allowedTools` | Tools that run without a prompt. Start with read-only tools |
| `--permission-mode dontAsk` | Denies all the rest. Without it, the action uses auto mode |

- Other sign-in methods: a subscription token, workload identity federation (no stored secret), or a cloud provider.

**Exam trap:** "comments only, nothing to maintain" → Code Review. "Change code or run on a schedule" → the Action.

**Lesson:** [GitHub Actions and Code Review](https://academy.claude.com/courses/claude-code-in-action/github-actions-and-code-review)

## Scheduled tasks and headless

| Option | Runs on | Select it when |
|---|---|---|
| **Cloud scheduled task** | Anthropic | The same prompt repeats. You want nothing to host |
| **Headless**, `claude -p` | Your computer or CI | The job needs your environment or a pipe |
| **`claude -p --bare`** | Your CI | The result must depend less on the setup of the machine |
| **Agent SDK** | Your application | The work is a part of your product (Python or TypeScript) |

**Cloud scheduled task** = prompt + repository + connectors + trigger
- Triggers: a schedule, an HTTP POST, or a GitHub event.
- It is a research preview. The shortest interval is one hour.
- It starts from a new clone of the default branch and pushes to a `claude/` branch.
- **All your connectors are included by default, also for writes.** Remove the ones that the task does not need.

**Headless**
- `-p` loads the same context as an interactive session: `CLAUDE.md`, hooks, skills, plugins and MCP servers.
- `--output-format json` gives a JSON result. With `--json-schema`, the data is in `structured_output`.
- `--resume <session_id>` continues with the full context.

```bash
claude -p "List the exported functions in src/style.js" \
  --output-format json \
  --json-schema '{"type":"object","properties":{"names":{"type":"array","items":{"type":"string"}}},"required":["names"]}' \
  | jq '.structured_output.names'
```

**`--bare`**
- It skips hooks, skills, plugins, MCP servers and `CLAUDE.md`. It starts faster.
- It still reads settings files, for example for permission rules. It does not use the subscription login, so set `ANTHROPIC_API_KEY`.
- Do not use it when the hooks are your safety check.

**Lesson:** [Scheduled tasks and headless](https://academy.claude.com/courses/claude-code-in-action/routines-and-headless)

## Put recurring work on a schedule

This lesson is about **routines** in Claude Tag (Slack).

**One message has five parts:** what to read, what to look for, what to post, when, and **what to do if there is nothing to report**.

*Example:* "@Claude each weekday at 9:00, compare the tracker with yesterday's messages in this channel. Post only overdue items, with the owner and a link. If there are none, post nothing."

- If a quiet day has no post, then each post is important.
- The first post is a draft. Correct it in the thread, and ask Claude to use the change for future runs.
- **A routine belongs to the channel, not to the person.** It continues after the author leaves. Anyone in the channel can list, change or stop it.
- `@Claude !scheduled` shows the list.

**Exam trap:** routines without an owner continue to use tokens. Review the list regularly.

**Lesson:** [Put recurring work on a schedule](https://academy.claude.com/courses/introduction-to-claude-tag/put-recurring-work-on-a-schedule)

## Steering long sessions

**Two habits:** define the work before the start, and steer during the run.

| Situation | Tool |
|---|---|
| The work is large or not clear | Plan mode. Read the full plan and correct it |
| The context is almost full | `/compact` **with an instruction**, for example `/compact Keep the API changes` |
| Claude goes in the wrong direction | Rewind (press `Esc` two times on an empty prompt) |
| A long side discussion | Rewind → "Summarize from here" |
| A long setup phase | Rewind → "Summarize up to here" |
| You can describe "done", but not the steps | `/goal` |
| You wait for an external state, for example CI | `/loop` |
| More than one agent on one codebase | Worktrees |

- Each prompt makes a checkpoint. You can restore the code, the conversation or both.
- To restore code can also remove **your own** later changes in the same file. Commit them first.
- **`/goal`:** a small, fast evaluator decides if the condition is met. It reads only the **transcript**. Thus, the condition must be visible in the output, for example a test result. Cancel with `/goal clear`.
- **`/loop`:** it repeats a prompt, with a fixed interval or an interval that Claude selects. A fixed loop stops after 30 days, or when you cancel it.
- A clean worktree is removed when the session ends. Files that Git ignores do not count as changes, so they can be deleted. `.worktreeinclude` lists the ignored files, for example `.env`, that go into each new worktree.

**Lesson:** [Steering long sessions](https://academy.claude.com/courses/claude-code-in-action/steering-long-sessions)

## Governing customizations

**Question:** how far can the work of one member reach other people?

| Customization | What it is |
|---|---|
| Skill | A folder of instructions and scripts that loads when necessary |
| Plugin | Skills plus other components. It cannot give a member access that the role does not have |
| Project | Shared files and instructions |
| Organization instructions | Guidance in all conversations of the organization |

Without rules, you get many copies of the same skill, workflows that nobody tested, and data that is shared too widely.

| Posture | Settings | Select it when |
|---|---|---|
| **Open build, reviewed spread** | Sharing on. Publishing = "Requires review" | People can experiment, and a group can review |
| **Centralized** | Sharing off. Publishing = "Off". Owners provide the skills | A central team already owns internal tools |
| **Fully open** | Sharing on. Publishing = "Open" | A small organization with high trust |

- One organization can use more than one posture, for example a stricter one for a payments team.
- With "Requires review", nobody can approve their own work.
- A skill can run only if its capability is on. Skills need code execution.

**Changes later**

| Action | Effect |
|---|---|
| Make the rules less strict | Easy |
| Make publishing stricter | Items that are already published **stay**. Review them |
| Turn off public projects | They become private, and stay private if you turn it on again |
| Remove a skill from the library | Permanent. All versions are deleted for all people |

**Exam trap:** a stricter publishing rule does not clean the library.

**Lesson:** [Governing customizations](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/governing-customizations)

## Recall questions

1. What limits the number of parallel sessions?
2. Two tasks change the same file. How do you run them?
3. Your plan is missing in a new worktree. Why?
4. What do you commit before you ask Claude to correct a bug?
5. Why is "one approval required" not sufficient for pull requests from agents?
6. When do you move a review finding into `CLAUDE.md`?
7. You want comments on pull requests and nothing to maintain. What do you use?
8. What does the GitHub Action do without a `prompt`?
9. What is the shortest interval of a cloud scheduled task?
10. Which items does `--bare` skip?
11. What can the `/goal` evaluator see?
12. The person who made a routine left the company. Does the routine stop?
13. You change publishing to "Requires review". What happens to the old skills?

## Answers

1. The number of changes that a person can review correctly.
2. In one session, one after another.
3. The worktree starts from the default branch of the remote, and the plan is not merged.
4. A test that fails for the correct reason.
5. GitHub can count the approval of a bot. Require a code owner who is a person.
6. When the same mistake occurs for the second time.
7. The managed Code Review.
8. It waits for a mention of `@claude`.
9. One hour.
10. Hooks, skills, plugins, MCP servers and `CLAUDE.md`.
11. Only the transcript.
12. No. It belongs to the channel.
13. They stay in the library until an owner removes them.
