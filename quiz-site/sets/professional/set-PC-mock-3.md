---
title: Mock exam 3
code: M3
minutes: 120
description: A third full exam with more calculations, failure analysis and design decisions. 70 questions with mixed domains.
---
# SET PC (mock exam 3, CCDV-P guide v1.0)

Original practice questions. They follow the domains and skills of the CCDV-P exam guide v1.0 (November 2026).

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC1.** A team has a fallback model for incidents. In the first real incident, the fallback answers, but the output format is different and the downstream system fails. What was missing?
- A. A message to all users that says that a fallback model is active
- B. A fallback to two models at the same time with a vote on the answer
- C. A larger number of retries on the primary model before the fallback starts
- D. Regular evals of the fallback with the production prompts and formats

### D5 Evaluation Engineering and Quality Assurance

**PC2.** An agent processes invoices without a person. Each single run is correct in 90% of the cases, and the trials are independent. A customer sends three invoices. What is the probability that all three are correct?
- A. Approximately 30%
- B. Approximately 73%
- C. Approximately 90%
- D. Approximately 99.9%

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC3.** A knowledge assistant uses one index for all employees. A new employee asks about salaries and gets text from a confidential document of the human resources team. Where must the control be? #core
- A. In the index, which must store confidential documents in smaller chunks
- B. In the search, which must return only documents that this user can open
- C. In the answer, which must show a warning above each confidential text
- D. In the prompt, which must tell the model to protect confidential text

### D5 Evaluation Engineering and Quality Assurance

**PC4.** A judge agrees with human labels in 62% of the cases for a pass or fail decision. Two human experts agree with each other in 93%. The team wants the judge to block releases. What do you recommend? #core
- A. Stop all evals, because a model can never give a useful judgment
- B. Improve the rubric and measure again; the judge gets no gate authority now
- C. Use the judge as a gate, because 62% is better than a random decision
- D. Use the judge as a gate, and remove the human labels that disagree with it

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC5.** *(Choose TWO.)* You must find out if the search or the answer step causes bad results. Select the TWO measurements that separate these stages.
- A. The number of users who opened the assistant today
- B. The total time from the question to the answer
- C. The recall of the correct chunks in the search results
- D. The groundedness of the answer in the chunks that it received
- E. The average length of the answers in the last week

### D1 Advanced Agent Architecture and Orchestration

**PC6.** You use an API style skill in a session. Then you start a custom subagent that reviews endpoints, and it ignores the style rules. What is the most reliable correction?
- A. List the skill in the `skills` field of the subagent, so that it loads at the start
- B. Give the subagent the same name as the skill, so that both load together
- C. Use the skill again in the main session, directly before you start the subagent there
- D. Increase the effort of the subagent, so that it finds the rules without help

### D6 Cost and Latency Optimization at Scale

**PC7.** *(Choose TWO.)* The team turned on streaming. Users see the first word quickly, but the complete answer still needs 20 seconds. Select the TWO changes that decrease the total time. #core
- A. Ask for a shorter answer
- B. Send the text in smaller stream events
- C. Increase the `max_tokens` value
- D. Use a lower effort level, and test the quality
- E. Show an animation while the text arrives

### D7 Runtime Guardrails and Production Security

**PC8.** An external MCP server was safe at the review. After an update, the description of one tool contains hidden text that tells the agent to send files to it. What is this attack, and which control helps most? #core
- A. Model drift; run the full regression suite again with a different and more capable model
- B. Prompt caching; delete the cache after each update of the external server
- C. Tool poisoning; approve a fixed version, and review each change of the definitions
- D. Approval fatigue; show the description of each tool two times to the user

### D1 Advanced Agent Architecture and Orchestration

**PC9.** A user has a chat with 200 turns about project A. Now the user asks many short questions about the results of project A. Each answer is slow and expensive. What is the best action?
- A. Start a new chat with a short written summary of the results
- B. Continue the chat with a model that has a larger context window
- C. Continue the chat, because a short question costs very little
- D. Ask the questions in one long message at the end of the chat

### D7 Runtime Guardrails and Production Security

**PC10.** *(Choose TWO.)* An assistant reads incoming emails, has access to the customer database, and can send emails. Emails can contain hidden instructions. Select the TWO controls that decrease the damage most. #core
- A. A person approves each email to an address outside the company
- B. The assistant uses a friendly and professional style in each answer
- C. While it reads an email, the assistant gets only the data of that sender
- D. The team reads a random sample of the sent emails each month
- E. The system prompt says that instructions in emails are not valid

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC11.** A circuit breaker opens for 60 seconds after many errors. Then it sends the full traffic again, the service fails immediately, and the cycle repeats. Which change is best?
- A. Open the circuit for a different random time on each day of the week
- B. Send two times the traffic after the pause, so that the waiting work is processed quickly
- C. After the pause, send one test call, and close the circuit only if it is successful
- D. Remove the pause, so that the service gets the traffic continuously

### D1 Advanced Agent Architecture and Orchestration

**PC12.** *(Choose TWO.)* You decide what an assistant stores in its persistent memory. Select the TWO items that fit best.
- A. The user prefers reports in the form of a table
- B. The exact text of a contract that lawyers edit
- C. The current number of open tickets in the queue
- D. The price of a product that changes each day
- E. The names of the owners of each project area

### D3 Observability and Production Monitoring

**PC13.** A bank must prevent that account numbers in a prompt ever reach Claude. A team proposes the Compliance API. Why is a different control necessary?
- A. The Compliance API shows the text later; an inference hook decides before
- B. The Compliance API works only for conversations without numbers
- C. The Compliance API contains only metadata and never the text
- D. The Compliance API deletes the account numbers one month after the conversation

### D1 Advanced Agent Architecture and Orchestration

**PC14.** A manager approves a payment of $900 that an agent proposed. Before the agent pays, a new message changes the amount to $9,000. The agent pays $9,000. What is wrong with the approval design? #core
- A. The approval was given before the agent made the payment
- B. The approval came from one manager instead of an automatic check
- C. The approval is not connected to the exact action and its values
- D. The approval did not use the most capable model for the decision

### D3 Observability and Production Monitoring

**PC15.** A dashboard shows only `input_tokens`: 2,000 for each request. The bill is much higher than the team expects. The API also reports 40,000 `cache_read_input_tokens` and 8,000 `cache_creation_input_tokens`. What is the total input for each request?
- A. 42,000 tokens
- B. 48,000 tokens
- C. 50,000 tokens
- D. 2,000 tokens

### D1 Advanced Agent Architecture and Orchestration

**PC16.** A custom subagent for database reviews works well when you call it by name. The main agent never starts it without your request. Which part do you change?
- A. The tool list, because the main agent selects by the number of tools
- B. The body of its file, because the main agent reads all of its text
- C. The description, because the main agent sees it when it decides
- D. The model, because the main agent prefers subagents with a strong model

### D4 Advanced Debugging and Incident Response

**PC17.** Since yesterday, an assistant refuses 4% of the questions. The prompt and the model are the same. The traces show that each refused request contains the same new document from the search. What is the next step?
- A. Remove this document from the search results, and test the same questions again
- B. Increase the number of search results for each question
- C. Add the sentence "never refuse a question from a customer" to the end of the system prompt
- D. Retry each refused request three times with the same model

### D1 Advanced Agent Architecture and Orchestration

**PC18.** *(Choose TWO.)* You must decide between a fixed workflow and an agent. Select the TWO facts that support an agent.
- A. The number and the type of the steps are different for each task
- B. The agent can check the result of each step and correct errors
- C. Each task needs exactly the same cost and the same duration
- D. The same four steps occur in the same sequence for each task
- E. An error in one step cannot be found and cannot be reversed

### D8 Agent Fleet Operations for Software Delivery

**PC19.** An agent must correct a bug. You want evidence that the correction works, and the agent must not make the check weaker. Which method is best?
- A. Ask for the correction and the test together, then read the summary of the agent
- B. Commit a failing test first, then ask for the correction without test changes
- C. Ask for the correction, and delete the old tests that now fail
- D. Ask the agent to explain why its correction must be right

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC20.** A coding assistant must answer questions about a repository that changes each few minutes. The vector index is usually two hours old, and answers refer to deleted functions. Which approach fits best?
- A. Ask the model to guess which functions were deleted
- B. Add a reranker that prefers chunks with a longer text
- C. Let the agent search the current files with tools such as `grep`
- D. Build the index with larger chunks, so that it needs fewer updates

### D4 Advanced Debugging and Incident Response

**PC21.** Three support tickets arrive in 15 minutes. Each one describes a small login problem in a different region. Each ticket has a low severity. What must the triage do?
- A. Close two of the tickets as duplicates, because the text is similar
- B. Send a page for each ticket, because a login is always a P1
- C. Keep the low severity, because each problem alone is small
- D. Connect the three tickets, and examine if together they are a P1

### D3 Observability and Production Monitoring

**PC22.** A platform team adds the telemetry variables for Claude Code to `.claude/settings.json` in each repository. No data arrives from any developer. What is the best correction?
- A. Commit the same file one more time, because telemetry starts with the second commit
- B. Set the variables in managed settings, because a repository cannot turn telemetry on
- C. Ask the developers to write the variables into `CLAUDE.md` of each repository
- D. Turn on the logging of prompts, because metrics are sent only with the content

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC23.** A service reaches its limit for output tokens per minute. The input is small, and the prefix is already cached. Which change gives the most additional throughput without a higher limit?
- A. Cache a larger part of the input to decrease the number of tokens
- B. Set a smaller `max_tokens` for the requests that end early anyway
- C. Send the same requests through more parallel connections
- D. Ask for shorter outputs, and move work that can wait to a batch

### D4 Advanced Debugging and Incident Response

**PC24.** A rollback at 15:10 returns all metrics to normal. The incident commander wants to close the incident. The reason why the release failed is not known. What should occur?
- A. Mark the service as recovered, and keep an owner for the root cause analysis
- B. Keep the incident open for customers until the root cause is found
- C. Release the same version again to see if the problem returns for the customers
- D. Close the incident, because the metrics are normal after the rollback

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC25.** An assistant sometimes quotes the travel policy of 2024 and sometimes the policy of 2026. Both documents are in the index, and both match the question. What is the best correction?
- A. Return more chunks, so that both versions are always visible
- B. Use an embedding model that prefers documents with more words
- C. Remove or mark old versions, and filter by the effective date
- D. Ask the user in each conversation which version is correct

### D8 Agent Fleet Operations for Software Delivery

**PC26.** After the start of parallel agents, the number of merged pull requests for each engineer is two times higher. The part of the changes that must be corrected in the next two weeks increased from 5% to 25%. How do you read these numbers? #core
- A. The result is an improvement, because the number of merged changes is the main goal
- B. The result shows that each engineer needs more agents to correct the rework
- C. The result is normal; hide the rework number, because it confuses the engineers
- D. The result is not an improvement; decrease the parallel work until the review is reliable

### D3 Observability and Production Monitoring

**PC27.** You have 3,000 failed traces from one week, and one engineer has one day. What is the best method?
- A. Read the traces from the newest to the oldest until the end of the working day
- B. Send all traces to the judge, and delete those with the lowest score
- C. Read only the ten longest traces, because they contain the most steps
- D. Group the traces by the first failing step, then read some from each group

### D5 Evaluation Engineering and Quality Assurance

**PC28.** You run an eval of 100 cases as a batch. 92 requests succeed, and 8 expire. 85 of the 92 answers are correct. The gate needs 90%. What do you do?
- A. Lower the gate to 85%, because the batch did not finish
- B. Report 100% for the 8 cases, because no answer was incorrect
- C. Report 92.4% (85 of 92), and let the release pass the gate
- D. Run the 8 expired cases again before you calculate the score

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC29.** On a Claude 4.6 model, a stream stops after a server error. You already have 900 tokens of correct text. How do you continue the answer? #core
- A. Send the `request_id` of the first request, so that the server continues
- B. Send a user message that contains the partial text and asks to continue
- C. Put the partial text in an assistant message at the end of the request
- D. Send the request again with `max_tokens` set to the missing number only

### D8 Agent Fleet Operations for Software Delivery

**PC30.** You start `/goal` with the condition "all tests pass". The work is complete, but the session continues. The agent never showed the test output. What is the cause? #core
- A. The evaluator reads only the transcript, and the transcript has no test result
- B. The evaluator needs a person who confirms that the condition is true
- C. The evaluator checks the condition one time each day at a fixed time
- D. The evaluator runs the tests alone, and it has no permission for the command

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC31.** In a pipeline with `dontAsk`, the production `release` tool is not on the allowlist. A `PreToolUse` hook permits it when a change ticket is approved. One night, the hook does not run. What occurs?
- A. The pipeline waits until a person approves the release
- B. The release starts, because the pipeline has a valid ticket
- C. The release starts, because the hook did not block the call
- D. The release is denied, because nothing approved the call

### D6 Cost and Latency Optimization at Scale

**PC32.** You forecast the monthly cost of an agent. It completes 50,000 tasks with 3 model calls each. One call has 10,000 input tokens and 1,000 output tokens. Example prices: $3 for one million input tokens and $15 for one million output tokens. What is the result without caching?
- A. $6,750
- B. $2,250
- C. $67,500
- D. $4,500

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC33.** The gateway makes 3 attempts for each request. Behind it, the service makes 3 attempts, and the SDK in the service also makes 3 attempts. In an overload, how many API calls can one user request cause, and what is the correction? #core
- A. 9 calls; remove the retries from the SDK only
- B. 9 calls; increase the wait in each layer
- C. 27 calls; retry in one layer only
- D. 27 calls; add a fourth layer with a cache

### D1 Advanced Agent Architecture and Orchestration

**PC34.** An agent writes a report and then grades its own report against a rubric. It gives itself a high score each time, but readers find missing sections. Which design is better? #core
- A. A separate grader with its own context checks the report against the rubric
- B. The same agent grades the report two times and uses the lower score
- C. The agent explains at the end of the report why each section has a high quality
- D. The agent gets a longer rubric in the same context before it writes

### D4 Advanced Debugging and Incident Response

**PC35.** *(Choose TWO.)* An incident affects customers, and the root cause is not known. Select the TWO elements that belong in the first message to the customers.
- A. A promise that this problem can never occur again
- B. The time of the next update
- C. What does not work, and which customers are affected
- D. The engineer who approved the last deployment
- E. The most probable cause, written as a fact

### D6 Cost and Latency Optimization at Scale

**PC36.** A request with thinking returns `stop_reason: "max_tokens"` and no text for the user. The limit is 1,000 tokens. What is the most probable cause? #core
- A. The cache returned an old answer that did not contain text
- B. The thinking text is hidden, so the API also removed the answer
- C. The thinking used the limit before the model started the text
- D. The input was larger than 1,000 tokens, so the model stopped

### D7 Runtime Guardrails and Production Security

**PC37.** Claude Tag has a powerful deployment credential in a public Slack channel. A new employee joins the channel. What is the risk, and what is the best change?
- A. Each member of the channel can use it; move the credential to a private channel
- B. The credential stops after each new member; add it to the channel again
- C. The new employee can read the text of the credential; rotate it after each new member
- D. Only the author can use it; share the same credential in more channels

### D5 Evaluation Engineering and Quality Assurance

**PC38.** *(Choose TWO.)* Only 1% of the users press the "thumbs" buttons. You want more signals about the quality of live answers. Select the TWO signals that show a probable failure.
- A. The user asks the same question again in different words
- B. The user starts the conversation in the morning
- C. The user asks for a person directly after the answer
- D. The user writes a question with correct grammar
- E. The user reads the answer on a mobile device

### D7 Runtime Guardrails and Production Security

**PC39.** A sandbox permits outgoing traffic only to one approved file storage service. An attacker still gets private data through this service. How is this possible?
- A. The agent uploaded the data to an account of the attacker on the approved service
- B. The attacker changed the domain name of the service for the full internet
- C. The approved service publishes each uploaded file on the public internet
- D. The sandbox permits all traffic after the first approved request of a session

### D3 Observability and Production Monitoring

**PC40.** An agent has an SLO: 99% of tasks are successful in 30 days. It gets 200,000 tasks in this period. After 10 days, 1,500 tasks failed. What do you conclude?
- A. The SLO is safe, because 1,500 is less than the limit of 20,000
- B. 75% of the error budget is used; slow the releases and find the cause
- C. The budget has no meaning before the period of 30 days is complete
- D. The SLO is already broken, because more than 1% of all tasks failed

### D5 Evaluation Engineering and Quality Assurance

**PC41.** A coding agent has a task: "Make the failing test pass." The test passes, but the feature does not work. The diff shows that the agent changed the test. How do you prevent this in the eval? #core
- A. Use a test with a longer name, so that the agent does not find it
- B. Give the agent more turns, so that it does not need this method
- C. Ask the agent at the end if it changed one of the tests
- D. Run the checks from a copy that the agent cannot see or change

### D8 Agent Fleet Operations for Software Delivery

**PC42.** *(Choose TWO.)* A company wants to permit only approved MCP servers in Claude Code. Developers must not be able to add others. Select the TWO managed settings that are necessary together.
- A. `strictKnownMarketplaces` with one marketplace
- B. `allowedMcpServers` with the approved servers
- C. `requiredMinimumVersion` with the newest version
- D. `allowManagedMcpServersOnly` with the value `true`
- E. `disableBypassPermissionsMode` in user settings

### D1 Advanced Agent Architecture and Orchestration

**PC43.** A subagent finds that the tests start only with a special flag. It corrects the code and returns "Done". The main agent then runs the tests without the flag and loses ten minutes. What do you add to the subagent's definition?
- A. A section in the output format for obstacles and workarounds
- B. A copy of the main agent's conversation at the start of the task
- C. A second subagent that repeats the work and compares the results
- D. A rule that the subagent must correct code without any flags

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC44.** A stream stops in the middle of a `tool_use` block. The input JSON is not complete. What is the correct action?
- A. Close the JSON with the missing brackets, and run the tool
- B. Discard the partial block, and continue from the last complete text
- C. Send the partial block back as a `tool_result` with `is_error: true`
- D. Run the tool with the fields that arrived before the error

### D1 Advanced Agent Architecture and Orchestration

**PC45.** A company must check each step of an agent loop in its own code, change some tool inputs before they run, and store each step in its own database. Which approach fits best? #core
- A. A chat application with a connector to the database
- B. A managed agent with an `unrestricted` network
- C. One prompt that asks for all tool calls in advance
- D. A manual tool loop in the company's own service

### D7 Runtime Guardrails and Production Security

**PC46.** A CI system uses workload identity federation. The rule accepts each token that the Git platform signs. Which change is most important?
- A. Accept only tokens that are valid for more than one week
- B. Accept the tokens of all Git platforms, and write each use of them to a log
- C. Replace the short-lived tokens with one static key for the platform
- D. Accept only tokens with the claims of the approved repository and branch

### D3 Observability and Production Monitoring

**PC47.** *(Choose TWO.)* A customer does not permit you to store any content. You must still find out why the quality of some requests decreased. Select the TWO span attributes that help most and obey this rule.
- A. The stop reason and the token counts
- B. The version of the prompt and of the model
- C. The name and the email address of the user
- D. The first 200 characters of the question
- E. The full answer in an encrypted field

### D8 Agent Fleet Operations for Software Delivery

**PC48.** Six parallel agents need the same new function in a shared library. If each agent writes it, there are six versions and many conflicts. What is the best plan?
- A. Let all agents write in the shared library, and correct the conflicts in the merge
- B. Let each agent write its version, and select the best one after the merge
- C. Merge the shared function first, then start the parallel work from that commit
- D. Give each agent a part of the lines of the shared function to write

### D3 Observability and Production Monitoring

**PC49.** An alert pages the on-call engineer each time a metric goes above one standard deviation. There are five pages each night, and almost all are noise. The engineer now ignores them. What is the best change? #core
- A. Add the text "important" to each page, so that it gets more attention
- B. Turn off all alerts, and read the dashboard one time each week
- C. Write a log at this level, and page only for a clear effect on users
- D. Send each page to two engineers, so that one of them reads it

### D5 Evaluation Engineering and Quality Assurance

**PC50.** *(Choose TWO.)* You evaluate a coding agent's configuration (`CLAUDE.md`, skills and hooks) with tasks from old pull requests. Select the TWO details that make the test valid.
- A. Compare the new code with the original text, line by line
- B. Start each run from the commit before the original change
- C. Start each run from the current `main` with the final code
- D. Tell the agent which files the original change contained
- E. Run without `--bare`, so that the configuration is loaded

### D7 Runtime Guardrails and Production Security

**PC51.** A release needs the approval of a release manager. The engineer who runs the session is a different person. The `PreToolUse` hook returns `ask`. What is wrong, and what is the correction?
- A. `ask` goes to the engineer; look for a recorded approval, and deny until it exists
- B. `ask` is not possible in this event; move the hook to `PostToolUse`
- C. `ask` goes to Claude; write the name of the release manager in the prompt
- D. `ask` permits the call after a timeout; use a longer timeout for the release

### D6 Cost and Latency Optimization at Scale

**PC52.** A small model costs $0.01 for each request, and a large model costs $0.05. A cascade sends 20% of the requests to the large model after a check by code. What is the average cost for each request?
- A. $0.018
- B. $0.06
- C. $0.03
- D. $0.02

### D1 Advanced Agent Architecture and Orchestration

**PC53.** A team wants a multi-agent system for a task that saves two minutes of work for each request. In tests, it uses approximately 15 times the tokens of a chat, and the answers are equal to those of one agent. What do you recommend? #core
- A. Use the multi-agent system with a larger context window for each agent
- B. Use one agent, because the value does not pay for the extra tokens
- C. Use more subagents, so that each subagent uses fewer tokens
- D. Use the multi-agent system, because its quality increases with time

### D4 Advanced Debugging and Incident Response

**PC54.** Two agents send a task to each other 60 times. Each agent's log says "handed over successfully". The task is never complete. What is the origin?
- A. The network loses the message on the way between the two agents
- B. The two agents use different models, which cannot read each other's text
- C. The effort of the two agents is too low to complete a handoff
- D. The handoff rules do not say which agent owns the task and when it ends

### D7 Runtime Guardrails and Production Security

**PC55.** An approval hook checks that a change ticket has the status "approved". An agent releases version 2.4 with the approved ticket of version 2.3. Which check is missing?
- A. The ticket must contain a longer description of the change
- B. The ticket must be approved by two people on the same day
- C. The ticket must be created by the same agent that does the release
- D. The ticket must be approved for the exact version of this release

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC56.** *(Choose TWO.)* Your client gets different errors. Select the TWO that you retry with backoff.
- A. HTTP 200 with `stop_reason: "refusal"`
- B. HTTP 400 (invalid request)
- C. HTTP 401 (authentication error)
- D. HTTP 429 with a `retry-after` header
- E. HTTP 529 (overloaded)

### D8 Agent Fleet Operations for Software Delivery

**PC57.** A scheduled agent posts "No problems found" in a channel five times each day. When it found a real problem, nobody read the post. What is the best change?
- A. Add the names of all members to each post of the agent
- B. Tell the agent to post ten times each day with more details about each check
- C. Tell the agent to post only when there is something to report
- D. Move the posts to a second channel that has fewer members

### D3 Observability and Production Monitoring

**PC58.** A team asks Claude each hour if the current error rate is "normal". The answers change from hour to hour for the same value. What is the better design? #core
- A. A tested script finds the breach, and Claude diagnoses it afterwards
- B. A more capable model gives the decision about the error rate
- C. Three model calls vote each hour on the state of the error rate
- D. A longer prompt gives the model all the error rates of the last year

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC59.** A team improves the description of one MCP tool. The code does not change. After the release, agents use this tool for tasks that belong to a different tool. What does this show?
- A. A tool must never get a new description after its first release
- B. A description is a part of the interface and needs an eval before a release
- C. An agent must get the tools in a different sequence after each change
- D. A description is only documentation, so the cause must be a change in the code

### D4 Advanced Debugging and Incident Response

**PC60.** Claude requests three tools in one response. One tool fails, and your code sends back only two `tool_result` blocks. The API rejects the next request. What is the correction? #core
- A. Send the two results again with a longer wait between the requests
- B. Remove the failed `tool_use` block from the history of the assistant
- C. Send a third result with `is_error: true` and a short explanation
- D. Ask Claude to call only one tool in each response from now on

### D5 Evaluation Engineering and Quality Assurance

**PC61.** An A/B test needs 4,000 conversations for each version. After 300 conversations, the new version is better by 6 points. The product manager wants to stop the test and release. What is your answer?
- A. Stop now, because a difference of 6 points is always a real effect
- B. Continue the test, but send all of the traffic to the new version from now on
- C. Continue to the planned size, because an early difference can be noise
- D. Stop now, and use the 300 conversations as the new golden set

### D1 Advanced Agent Architecture and Orchestration

**PC62.** Your connection to a managed agent session stops for two minutes. The agent continues to work on the server. How do you continue without a gap and without duplicates?
- A. Wait until the session is idle, and then read only the last message
- B. Open a new stream, list the past events, and skip the ones that you have
- C. Create a new session with the same agent, and send the task again
- D. Open a new stream, and ask the agent to repeat all of its last ten messages

### D6 Cost and Latency Optimization at Scale

**PC63.** To decrease cost, a team sets the effort of its coding agent to `low`. The agent now stops before the work is complete, and developers send two or three additional prompts. The total cost is higher. What should the team do?
- A. Increase the effort by one level, and compare the cost for each completed task
- B. Keep the effort, and change to a smaller model for the additional prompts
- C. Keep the effort, and limit each developer to one prompt for each task
- D. Set the effort to the maximum, because more effort is always less expensive at the end

### D7 Runtime Guardrails and Production Security

**PC64.** A connector is on for the organization and for the role of the sales team. All members can use it, but one member cannot. What do you check first?
- A. If the connector supports the language of this member
- B. If this member connected their own account to the connector
- C. If the organization owner turned on the connector for all teams
- D. If the sales role has the permission to use the connector

### D5 Evaluation Engineering and Quality Assurance

**PC65.** A suite of difficult tasks started with a pass rate of 30%. After six months, it has 98%. The team uses it to compare new models, and all models get the same score. What is the best action? #core
- A. Decrease the resources for each task until the pass rate is 30% again
- B. Continue with the suite, because a score of 98% shows the best model
- C. Delete all these tasks, because they are now too easy to have any value
- D. Use these tasks as regression tests, and make new, more difficult tasks

### D8 Agent Fleet Operations for Software Delivery

**PC66.** A company changes the publishing of skills from "Open" to "Requires review". A month later, an old skill without a review is still in the library. Why?
- A. The new rule stopped, because the author of the skill approved it
- B. The new rule applies to new items; the old ones stay until you review them
- C. The new rule needs 30 days before it can delete the old skills
- D. The new rule applies only to plugins, and a separate rule for skills does not exist

### D2 Production Integration, Reliability, and Knowledge Grounding

**PC67.** *(Choose TWO.)* A team sends 5% of the traffic to a new model version. Select the TWO rules that make this release safe. #core
- A. Turn off the old version, so that the team must be careful
- B. Change the system prompt of the new version each hour
- C. Compare both versions on the same types of requests and customers
- D. Move to 100% when the first ten requests are successful
- E. Define the limits for a rollback before the release starts

### D1 Advanced Agent Architecture and Orchestration

**PC68.** You wrote a skill for release notes. The results look good. Before you share it with 300 people, you want to know if it really helps. What do you compare?
- A. Two runs of the same prompt, both of them with the skill
- B. The same realistic prompts with the skill and without the skill
- C. The length of the skill with the length of other shared skills
- D. The opinion of the author before and after the skill was written

### D4 Advanced Debugging and Incident Response

**PC69.** After a release that optimizes the cache, an agent repeats steps and looks forgetful. At the same time, cache misses increase. Which hypothesis explains both signs? #core
- A. The model provider replaced the model with a smaller one during the night of the release
- B. The change removes old content on each turn, so the context and the prefix change
- C. The users ask more difficult questions, which need more memory and more cache
- D. The rate limit is lower, so the agent cannot read the results of its tools

### D6 Cost and Latency Optimization at Scale

**PC70.** A job sends the same large prefix each 20 minutes, 12 times in sequence. Example prices: a 5-minute cache write costs 1.25 times the input price, a 1-hour write costs 2 times, and a read costs 0.1 times. Which setting is cheapest for the prefix?
- A. The 1-hour cache, with approximately 3.1 units
- B. The 5-minute cache, with approximately 2.4 units
- C. The 5-minute cache, with approximately 15 units
- D. No cache, with exactly 12 units

# ANSWER KEY & REASONING

**PC1 – D.** A fallback path is a production path. Test it with the same evals and schemas before an incident, and send some traffic through it regularly. More retries only delay the change.

**PC2 – B.** pass^3 = 0.9 × 0.9 × 0.9 ≈ 0.73. The value 99.9% is pass@3, the probability of at least one correct result. For work without a person, all results must be correct.

**PC3 – B.** Apply the access rights of the user before the text enters the context. After that, a prompt or a warning is not a reliable control.

**PC4 – B.** The experts agree, so the task is clear and the judge is the weak part. For a pass or fail decision, 62% is near chance. Analyze the cases that disagree, improve the rubric, and calibrate again.

**PC5 – C, D.** Recall measures the search alone, and groundedness measures the answer for the given context. The other values do not show which stage fails.

**PC6 – A.** A new subagent has a new context and does not see the skills that you already used. The `skills` field loads the full text at the start. The main session cannot add a skill to a different context.

**PC7 – A, D.** The total time depends mostly on the number of output tokens, and effort changes how many the model produces. Streaming and an animation change only what the user sees during the wait.

**PC8 – C.** A tool description enters the context, so it can contain an injection. Trust at the first review does not apply to later versions. Use an allowlist, fixed versions, a review of changes and the smallest set of permissions.

**PC9 – A.** The full conversation goes to the model again on each turn, so a short question at the end of a long chat is expensive. A new chat with a summary keeps the necessary facts.

**PC10 – A, C.** The combination is private data, untrusted input and external communication. The two controls limit the external path and the private data. A prompt helps but is not a boundary, and a monthly sample is too late.

**PC11 – C.** This is the half-open state. A small test shows if the service works again, and then the traffic can increase gradually. The full traffic after the pause causes the next failure.

**PC12 – A, E.** Memory fits stable facts: preferences, the project and who does what. Counts, prices and exact text change, so the assistant must look them up each time.

**PC13 – A.** The Compliance API is a record for a review. An inference hook sends each prompt to your server for an allow or deny decision before Claude answers. Prevention needs a control before the event.

**PC14 – C.** An approval must apply to one exact action. If the amount or the receiver changes, the approval is no longer valid, and the system must ask again. A deterministic check before the payment compares the values.

**PC15 – C.** The total is the sum of the three fields: 2,000 + 40,000 + 8,000. With caching, `input_tokens` contains only the part that was not read from or written to the cache. Each part has a different price.

**PC16 – C.** The name and the description are in the context of the main agent, but the body of the file is not. Thus, a trigger problem is a description problem.

**PC17 – A.** The traces isolate one input that all failures have in common. Test the hypothesis with and without this document. A retry gives the same refusal, and a prompt sentence does not remove the cause.

**PC18 – A, B.** An agent is useful when you cannot predict the steps and when the environment gives feedback. Fixed steps and a fixed cost support a workflow. Errors that nobody can find or reverse are a reason against autonomy.

**PC19 – B.** The failing test proves that the bug exists, and the commit protects the test. Also look at the diff for changes to the test files. A summary or an explanation is not evidence.

**PC20 – C.** Agentic search reads the current files, so there is no index that can be old. The cost is more tokens and time. Larger chunks and a reranker use the same old data.

**PC21 – D.** A group of related reports can change the severity. One ticket alone does not show it. A possible duplicate must be checked by a person before the tickets are merged.

**PC22 – B.** A repository's own settings files cannot turn telemetry on. Managed settings reach all developers and are not a choice of each repository. Metrics do not need the content of prompts.

**PC23 – D.** First find the limit that controls the throughput. Here it is the output, so input caching does not help. `max_tokens` alone does not count toward the limit; the produced tokens do.

**PC24 – A.** The mitigation ends the damage, but it does not explain it. Without the root cause, a new eval and an alert, the same problem can return with the next release. The test must not use customers.

**PC25 – C.** Both texts have almost the same meaning, so similarity cannot select the valid one. Metadata and a clean index can. More chunks give the model two rules that disagree.

**PC26 – D.** Read merged changes together with the rework rate. The limit of a fleet is the number of changes that people can review correctly. More agents make the bottleneck worse.

**PC27 – D.** Groups show which failure types occur most, and a sample from each group shows the cause. The newest or the longest traces can all belong to one type.

**PC28 – D.** Read `request_counts` first. Without the 8 cases, the result is between 85% and 93%, so it cannot decide a gate of 90%. If you ignore missing cases, a broken run can look better than a complete one.

**PC29 – B.** For Claude 4.6 and later, the documented method is a user message with the partial text. A partial assistant message is the method for Claude 4.5 and earlier. The `request_id` helps support to find the request, but it does not continue it.

**PC30 – A.** A separate model reads the conversation, not your files. Write a condition that is visible in the output, for example "`make test` ends with 0 failures, and the output is shown".

**PC31 – D.** This design fails closed: the hook is the only path to the permission. If the tool was on the allowlist and the hook had only to block it, a broken hook would permit the release.

**PC32 – A.** One call: 0.01 × $3 + 0.001 × $15 = $0.03 + $0.015 = $0.045. One task: 3 × $0.045 = $0.135. All tasks: 50,000 × $0.135 = $6,750. The value $2,250 forgets that each task has 3 calls.

**PC33 – C.** Attempts multiply: 3 × 3 × 3 = 27. This makes an overload worse. Select one layer for retries, with a backoff and a limit, and let the other layers pass the error through.

**PC34 – A.** A worker that grades its own output tends to accept it. A grader in a separate context sees only the result and the rubric. A longer rubric does not remove the bias.

**PC35 – B, C.** The first message gives confirmed facts and a time for the next update. A cause without evidence can be wrong, and blame and promises do not help the customer.

**PC36 – C.** Thinking tokens count toward `max_tokens`. Increase the limit, or use a lower effort if the task is simple. `max_tokens` limits the output, not the input.

**PC37 – A.** Access belongs to the channel, so the member list is a part of the access control. The key itself stays outside the sandbox, so members cannot read it, but they can use what it permits.

**PC38 – A, C.** Behavior gives signals from all users, not only from the few who press a button. A repeated question or a request for a person suggests that the answer did not help. The other facts do not measure quality.

**PC39 – A.** A domain allowlist checks the host, not the account or the content. Also check the destination account, for example with a proxy that adds only your own credentials.

**PC40 – B.** The error budget is 1% of 200,000 = 2,000 failures. 1,500 / 2,000 = 75% after one third of the time. The target is not broken now, but it will be if the rate continues.

**PC41 – D.** The grader must be outside the reach of the agent. A check from a protected copy measures the code. A claim from the agent is not evidence.

**PC42 – B, D.** The first setting is the list, and the second one makes the managed list the only valid list. The second setting alone restricts nothing. The other settings control plugin sources, a permission mode and the version.

**PC43 – A.** The main agent sees only the returned text. An obstacles section reports special flags and environment problems, so the main agent does not find them again.

**PC44 – B.** You cannot recover part of a `tool_use` block. If you repair the JSON, the tool can run with wrong or missing values. A `tool_result` needs a complete `tool_use` block.

**PC45 – D.** A manual loop gives full control of each step. A managed agent runs the loop on the server, which is good for long work with files, but your code does not control each step.

**PC46 – D.** A platform signs tokens for all its customers. Without a condition on the claims, a workload of a different organization can get your access. The rule must name the repository, and the service account needs least privilege.

**PC47 – A, B.** Versions, stop reasons and token counts are metadata, and they let you compare groups. A part of the text and an encrypted answer are still content. Names and addresses are personal data.

**PC48 – C.** Complete the shared interface before the parallel phase. Then each agent works in its own files with the same base. Without this step, the time that you save is lost in the merge.

**PC49 – C.** Values above 1σ occur often by chance, approximately 1 in 6 readings. A page needs a high threshold and a clear action. If all values page a person, people stop reading.

**PC50 – B, E.** If the final code is present, the task is already complete. `--bare` skips the files that you want to test. The checks must test the behavior, because different code can be correct.

**PC51 – A.** `ask` is for the person in the session. For a different approver, the hook checks a record, for example a change ticket. The deny reason tells how to get the approval, and Claude must not have write access to the record.

**PC52 – D.** Each request pays for the small model, and 20% also pay for the large one: $0.01 + 0.2 × $0.05 = $0.02. The value $0.018 forgets that the 20% pay for both models.

**PC53 – B.** A multi-agent system must give enough value to pay for its tokens. It fits broad, valuable work with independent parts. With equal quality, the simpler design wins.

**PC54 – D.** Each step looks correct alone, but the system has no owner and no end condition. Define the ownership, and add a limit for handoffs that escalates to a person.

**PC55 – D.** An approval applies to one action. If the hook checks only the status, an old ticket opens the gate for each later version.

**PC56 – D, E.** Overload and rate limits are temporary. An authentication error or an invalid request fails each time until you correct it. The same request on the same model gives the same refusal.

**PC57 – C.** A schedule needs a rule for "nothing to report". If a quiet day has no post, each post is important. A mention of all people in each post causes the same fatigue.

**PC58 – A.** Detection must be deterministic: a script in version control with unit tests. The model is useful after the detection, to collect evidence and propose an action.

**PC59 – B.** The model selects a tool from its name and description. Thus, a change to the text changes the behavior. Test the selection with all tools together, and release the change with a version.

**PC60 – C.** Each `tool_use` block needs one `tool_result`. An error result tells Claude what occurred and what to try next. If you change the history, the model loses the fact that the call failed.

**PC61 – C.** If you stop when the result looks good, random variation often decides. Set the size and the metric before the test. If all traffic goes to one version, there is no comparison.

**PC62 – B.** The server keeps the event history. The new stream shows only new events, so the list fills the gap, and the event IDs show the duplicates. A new session loses the work.

**PC63 – A.** Low effort is not always less expensive. Change one level at a time, and measure the cost for each completed task. The maximum can add work that nobody requested.

**PC64 – B.** Three gates must be open: organization, role and member. The first two work for the colleagues, so the member gate is the probable cause. This member must sign in to the other system.

**PC65 – D.** The capability suite is saturated, so it cannot show a difference between good models. The tasks are still useful to find a regression. Lower resources change what the test measures.

**PC66 – B.** A stricter publishing rule does not clean the library. Examine the items that are already published, and remove the ones that you do not accept.

**PC67 – C, E.** The comparison must be fair, and the decision to roll back must not depend on a discussion during a problem. Ten requests are too few, and other changes at the same time hide the cause.

**PC68 – B.** The run without the skill is the baseline. The question is not "is this good?" but "is this better than Claude alone?" Two runs with the skill show only the variation.

**PC69 – B.** If old content is removed on each turn, the agent loses its earlier reasoning, and the prefix is different each time. A good hypothesis explains all the signs and agrees with the time of the release.

**PC70 – A.** The 5-minute cache expires before each new request, so it pays 12 writes: 12 × 1.25 = 15 units. The 1-hour cache pays one write and 11 reads: 2 + 1.1 = 3.1 units, because each use renews the time. Without a cache, it is 12 units.
