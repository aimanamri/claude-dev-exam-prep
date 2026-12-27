# CCDV-P module notes: D7 Runtime Guardrails and Production Security

> 🏠 [[claude-dev-exam-prep/Developer Exam Prep|Developer index]] · [[claude-dev-exam-prep/04-ccdv-p-blueprint-notes|Blueprint notes]]

9 lessons, approximately 79 minutes. Exam weight: 11%. These are my own summaries of the lessons, read on 2026-12-27. Product names, versions and limits can change.

**The module in one line:** a prompt is a request. A hook, a permission rule, a sandbox and a limited credential are controls. Use more than one layer.

## MCP

**Why it exists:** the owner of the service maintains the integration. An API change is work for them, not for your team.

| Feature | Use for | Who maintains it |
|---|---|---|
| Tool | Your own systems | You |
| Skill | Your procedures | You |
| MCP | Services of other companies | The service provider |

**MCP connector in the Messages API** (beta header `mcp-client-2025-11-20`) has two parts:
- `mcp_servers`: the connection. `type`, `url`, `name`, and an optional `authorization_token`.
- An `mcp_toolset` entry in `tools`: which tools Claude can use. The default is all of them.

**Least privilege: turn all tools off, then turn on the ones that you need**

```python
TOOLSET = {
    "type": "mcp_toolset",
    "mcp_server_name": "linear",
    "default_config": {"enabled": False},
    "configs": {"list_issues": {"enabled": True}, "get_issue": {"enabled": True}},
}
```

- Fewer tools also use fewer tokens.
- In `configs`, use the tool name **without** the server prefix. The API ignores an unknown name without an error, and the tool stays off.
- Also limit the token. Give it read permission only. Then two layers prevent a write.
- The connector needs a public HTTPS URL. It cannot reach a local server on your computer.

**Lesson:** [MCP](https://academy.claude.com/courses/claude-platform-101/mcp)

## Hooks: the basics

**A hook is deterministic.** An instruction in `CLAUDE.md` is usually followed. A hook runs each time that its event occurs.

| Part | Example |
|---|---|
| Event | `PreToolUse` |
| Matcher | `Edit` or `Write` |
| Command | A script or a formatter |

| Event | When |
|---|---|
| `PreToolUse` | Before a tool call. It can block |
| `PostToolUse` | After a successful call. Use it to format and to log |
| `PostToolUseFailure` | After a failed call |
| `UserPromptSubmit` | When you send a prompt, before Claude reads it |
| `Stop` | When Claude finishes its response |
| `Notification` | When Claude sends a notification |

- The hook gets JSON on standard input.
- **Exit 0:** continue. **Exit 2:** block, and Claude reads the text from standard error. **Other codes:** an error that does not block.
- Project hooks are in `.claude/settings.json`. Commit the file, and the full team has them.
- Use `CLAUDE_PROJECT_DIR` in the path of a script.
- `/hooks` shows the list, but you cannot edit it there.

**Two gaps to remember**
- A change from a shell command, for example `sed`, does not start an `Edit|Write` hook.
- In the terminal, Claude Code reads project settings only from the folder where the session starts. A session in a subfolder can skip the hooks without a warning.

**Lesson:** [Hooks (Claude Code 101)](https://academy.claude.com/courses/claude-code-101/hooks)

## Hooks: control the result

**Exit 1 does not block.** This is the most frequent error. Use exit 2.

| Event | Effect of exit 2 |
|---|---|
| `PreToolUse` | The tool call does not run |
| `Stop` | Claude continues to work |
| `PostToolUse` | Nothing stops, because the tool already ran. Claude reads the message |
| `SessionStart`, `Notification` | Nothing is blocked |

**For more control, print JSON and exit 0.** In a `PreToolUse` hook, set `permissionDecision`:

| Value | Effect |
|---|---|
| `allow` | The call runs |
| `deny` | The call stops. Claude reads the reason |
| `ask` | A person decides |

- `updatedInput` changes the call. It replaces the **full** input object. Include also the fields that you do not change.

**Stop hook that runs tests: use JSON, not exit 2.** With exit 2, Claude Code can read `No such file` in the test output as "the hook script is missing". Then it lets Claude stop. Print `{"decision": "block", "reason": "..."}`, exit 0, and print nothing else.

```bash
#!/bin/bash
# .claude/hooks/tests-pass.sh: keep Claude working until the tests pass.
if ! make test > /tmp/test.log 2>&1; then
  tail -n 50 /tmp/test.log | jq -Rs '{decision: "block", reason: .}'
fi
exit 0
```

**A broken hook usually fails open.** For example, with an incorrect path or no `jq`, the action continues. Test each hook with a safe example. For a security gate, set `"onFailure": "block"`.

**Other uses**
- `SessionStart` with the `compact` matcher: its plain text goes into the context after a compaction. Use it to give back important state, for example `git status --short`. The output of `PostCompact` does not go into the context.
- To examine shell commands, match `Bash` **and** `Monitor`. Both run commands.

**Lesson:** [Hooks](https://academy.claude.com/courses/claude-code-in-action/hooks)

## Hooks as approval gates

**Guardrail or gate:** a guardrail allows or blocks without a person. A gate stops until a person approves.

| Approver | How |
|---|---|
| The person who runs the session | The hook returns `ask` |
| Another person, for example a release manager | The hook looks for a **recorded approval**. It returns `deny` until the record exists |

- An `ask` needs a person. In a run without one, Claude Code denies the call.
- The reason of an `ask` goes to the person. The reason of a `deny` goes to Claude. Thus, write how to get the approval in the `deny` reason.
- Claude must not have write access to the approval record.
- Check that the ticket is approved **for this version**.
- Make the default branch of the script a `deny`.

**Where you put the hook**

| Location | Who can turn it off |
|---|---|
| `.claude/settings.json` in the repository | The engineer, for example with `disableAllHooks` in local settings |
| Managed settings | Only the administrator |

**Managed settings for a regulated company**

| Setting | Control |
|---|---|
| `permissions.deny` | Stops tools, for example reads of `.env` |
| `allowManagedPermissionRulesOnly` | Only managed rules count. `--allowedTools` is ignored |
| `disableBypassPermissionsMode` | No bypass mode |
| `sandbox.enabled` + `failIfUnavailable` | No sandbox, no start |
| `sandbox.network.allowedDomains` + `allowManagedDomainsOnly` | Shell commands reach only the listed hosts |
| `allowManagedHooksOnly` | Only managed hooks run, with a few exceptions. Hooks in the repository stop |
| `allowedMcpServers` + `allowManagedMcpServersOnly` | An allowlist for MCP servers. The second setting alone restricts nothing |
| `strictKnownMarketplaces` | Only approved plugin sources |
| `requiredMinimumVersion` | No old versions without these controls |

**Why you need layers**
- A `deny` on `WebFetch` does not stop `curl` in a shell. The sandbox network list does.
- The sandbox covers only shell commands. It does not contain hooks or local MCP servers.
- `Bash(git push *)` is too wide, because a force push also matches. Write exact rules, for example `Bash(git push origin HEAD)`.
- If `make test` is allowed, a changed `Makefile` can run any command.
- Settings from the admin console are easier to avoid. For strong control, use MDM (device management) on company devices.
- By default, only the **first** managed source with a policy key counts, and the admin console is first. One key there can make the MDM file have no effect.

| Metric | Example |
|---|---|
| Leading | Waiting time at each gate |
| Lagging | Gate violations that reached production |

**Lesson:** [Hooks as approval gates](https://academy.claude.com/courses/ai-native-sdlc-playbook/hooks-as-approval-gates)

## Permission modes

| Mode | What runs without a prompt | Use for |
|---|---|---|
| **Manual** (`default`) | Reads in the working directory | Sensitive work |
| **Accept edits** | Reads, edits and common file commands | Changes that you review later |
| **Plan** | Reads. Claude proposes, but does not change files | Research and design |
| **Auto** | Most actions. A classifier model examines them first | Work without your attention |
| **Don't ask** | Reads and pre-approved tools. The rest is denied | CI and scheduled scripts |
| **Bypass** | Almost all | Only in an isolated container or virtual machine |

- `Shift+Tab` changes between manual, accept edits, plan and auto.
- Permission rules in the settings apply in all modes.

**Auto mode**
- The classifier looks for actions that go further than your request: production deployments, force pushes, sensitive data to an external host, permanent deletion of files.
- It examines **intent, not correctness**. Incorrect code that is not dangerous passes.
- Thus, use it together with a `Stop` hook that runs the tests.

**Exam trap:** for a CI job, select `dontAsk`, not bypass. The job continues, and unknown actions are denied.

**Lesson:** [Permission modes](https://academy.claude.com/courses/claude-code-in-action/permission-modes)

## Trust it: verify unsupervised runs

**Rule:** adjust the checks to the supervision. A run that nobody saw needs the most checks.

1. **Read the diff, not the summary.** A good summary can hide a file that must not change.
   - `git diff` does not show new, staged or committed files. Use `git diff <start commit>`, then `git status`.
   - Look first at the planned files, then at all other files.
2. **Make the tests a gate.** A `Stop` hook runs them. A `PostToolUse` hook runs lint and type checks. Do not accept the statement "tests pass" without the output.
3. **Get a second opinion.** A new session or subagent has no memory of the decisions, so it finds more.
4. **For headless runs,** check the JSON result and the exit code.

- Keep unattended work in auto mode, not in bypass.
- `--bare` skips your hooks. Do not use it for these runs.

**Lesson:** [Trust it: Verifying unsupervised runs](https://academy.claude.com/courses/claude-code-in-action/trust-it-verifying-unsupervised-runs)

## Connectors

A connector lets Claude use another application, for example a drive or a ticket system. **Three gates must be open:**

| Gate | Who controls it | If it is closed |
|---|---|---|
| Organization | Owner | Nobody sees the connector |
| Role | Owner | This group does not have it |
| Member | The member connects an account | The member has it, but cannot use it |

- Claude uses the **permissions of the member** in the other system. It cannot open a file that the member cannot open.
- Write and delete tools have three values: always allow, needs approval, blocked. Block them for read-only access.
- **Start with read-only.** Add write access when a workflow needs it and the risk owner approves.
- To remove access later is possible, but it breaks workflows. Tell the members first.
- **Enterprise-managed authorization (EMA):** the identity provider gives the access centrally. The member does not connect an account. The provider of the connector must support it.
- New custom roles start with "needs approval". Roles that existed before were set to "always allow". Check them.

**Exam trap:** "the connector is on, but this one user cannot use it" → look at the member gate.

**Lesson:** [Connectors](https://academy.claude.com/courses/deploying-claude-enterprise-with-confidence/connectors)

## How a multiplayer agent is different

| | Single-player agent | Multiplayer agent |
|---|---|---|
| Identity | Works as **you**, with your credentials | Works as **itself**, with its own credentials |
| Memory | Yours | Shared. It grows from all the people who work with it |
| Context | What you give it | What the team writes in shared places |
| Who decides the access | You | The team |

- Its own identity makes the audit clear and lets you give it only the access that it needs.
- Shared access also means that each person in the channel has the same capability. Thus, the members of the channel are part of your access control.

**Lesson:** [How is a multiplayer agent different from traditional AI tools?](https://academy.claude.com/courses/building-effective-human-agent-teams/how-multiplayer-agents-differ)

## Claude Tag admin guide

Claude Tag is Claude in Slack channels, with its own accounts. The guide is long. These are the points about security and operation.

**Six decisions for the administrator:** where it works, who can use it, what it can touch, how it behaves, what it remembers, and what it costs.

**Scopes add up**

| Scope | Reach |
|---|---|
| Slack | All channels |
| Workspace | One paired workspace |
| Channel | One channel |

- An **access bundle** has connections, repositories, domains, plugins and instructions. You attach it to a scope.
- A channel gets its own bundles **plus** all the bundles above it. A lower scope cannot remove access.
- Two credentials for the same host: the **narrowest** scope wins. If that credential fails with 401 or 403, there is no fallback.
- Instructions are joined from top to bottom.
- A running thread keeps its first instructions, skills and plugins. Test a change in a **new** thread.

**Who can use it, where it answers and what it can touch are three different settings.** Only the bundles control credentials.

**Security facts**
- A public channel is usually open to all people in the workspace. Put strong credentials only on private channels.
- Channels with guests are off by default. The same setting controls channels that you share with another company.
- The sandbox does not have the keys. A proxy at the network boundary adds the credential to a permitted request.
- A **connection** belongs to Claude Tag and is shared. A **connector** belongs to one member and works only for the requests of that member.
- Pull requests come from the Claude GitHub App. Thus, the person who asked can approve them. To get a second person, require **two** approvals and dismiss old approvals after a new commit.
- One-to-one direct messages usually run on the account of the member. Group messages work like a channel.

**Memory**

| Channel | Reads | Writes |
|---|---|---|
| Public | Shared workspace memory | Shared workspace memory |
| Private | Shared memory and its own | Only its own |

- If you delete a memory file, the transcripts stay.
- Claude Tag is not covered for protected health information (PHI). Keep PHI out of all the places that it can read. It is also not available with Zero Data Retention.

**Cost and hard limits**
- Channel work uses the balance of the organization. There is a limit for the organization and for each channel. When one is reached, Claude Tag declines new work.
- "Reply only when mentioned" is guidance, for each channel. Enforced controls are the spend limit, the "who can tag" setting and the on/off switches.

**Rollout:** one pilot channel of the admin team → one team with real work → all teams that ask. Start with broad read access and limited write access.

**Exam trap:** if a channel has too much access, do not look only at the channel. The bundle can come from the workspace or from the Slack scope.

**Lesson:** [Claude Tag admin guide](https://academy.claude.com/tutorials/claude-tag-admin-guide)

## Recall questions

1. You enabled `linear_list_issues` in `configs`, but the tool is off. Why?
2. Which exit code blocks a tool call? What does exit 1 do?
3. Can a `PostToolUse` hook stop an edit?
4. How must a `Stop` hook that runs tests block?
5. In CI, a hook returns `ask`. What occurs?
6. Why is a hook in the repository not a strong gate?
7. `WebFetch` is denied, but data can still leave. How, and what stops it?
8. Auto mode accepted incorrect code. Is this a fault of the classifier?
9. Which mode do you use for an unattended CI job?
10. What do you read first after an unattended run?
11. Name the three gates of a connector.
12. Two credentials for one host exist, at the workspace and at the channel. Which one does Claude Tag use?
13. Why do you require two approvals for pull requests from Claude Tag?

## Answers

1. The name has the server prefix. Use `list_issues`.
2. Exit 2 blocks. Exit 1 is an error that does not block.
3. No. The edit already occurred. Claude reads the message and can correct it.
4. With JSON (`"decision": "block"`) and exit 0.
5. The call is denied, because nobody can answer.
6. An engineer can turn it off in local settings, and a session in a subfolder can skip it.
7. Through a shell command such as `curl`. The sandbox network list stops it.
8. No. It examines intent, not correctness. Tests examine correctness.
9. `dontAsk`, with a list of pre-approved tools.
10. The diff from the start commit, and then `git status`.
11. Organization, role and member.
12. The credential of the channel. There is no fallback.
13. The app is the author, so the person who asked can give one approval.
