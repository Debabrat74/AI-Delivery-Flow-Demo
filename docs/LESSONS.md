# AI Delivery Flow Demo: lessons log

PM lessons from building the demo, for the LinkedIn showcase. Each entry: what happened, what it teaches, and what a PM should do next time.

## D1. Connect to Jira in stages, and let each failure name its layer (Dec 20, 2026)

**What happened.** The Jira test returned three different answers as we went. "configured: false" meant the app could not see the settings, because they were typed in a different terminal window. "configured: true, 401" meant the app reached Jira but Jira rejected the login. The 401 came from typing the placeholder text literally as the email. Once the real values were in, the status call returned the user and project.

**What it teaches.** A status check should separate "not set up," "set up but rejected," and "working." Each state points to a different fix, so you never have to guess which layer broke.

**PM takeaway.** For any external integration, require a status endpoint with those three states in the spec before build starts. It turns an hour of guessing into a two-minute check, and it lets a non-developer verify the connection without reading code.

**Also noted.** The /docs page is generated from the code, not written by hand. It is a built-in test console and a live contract, and it must sit behind login before the app goes on a public server.

## D2. Most API frameworks generate a test console for free (Dec 20, 2026)

**What happened.** The /docs page in the app looked like a product screen at first. It is not. FastAPI, the framework the app is built on, creates it automatically from the code. Every action the API offers appears as a listed endpoint, and each one can be run from the page.

**What it teaches.** Most modern API frameworks do this. The page works as a test bed (try an action without building a UI), a live contract (the exact inputs and outputs), and a shared reference for developers, testers, and PMs.

**PM takeaway.** Before asking for a UI, ask whether the API page already gives you a working demo and a testable contract. Keep it behind login on any public server, since it lets anyone run every action.

## D3. An AI drafter is only as accurate as the context it gets (Dec 21, 2026)

**What happened.** The first real PRD draft was well organized: problem, users, goals, requirements, and out-of-scope items. But it described a product this app doesn't have. It mentioned task boards, lists, and team managers. The drafter only sees the one-line requirement, so it filled the gaps from general knowledge.

**What it teaches.** AI output looks confident even when it's about the wrong product. The quality of a draft depends on the context it's given, not only the request.

**PM takeaway.** Before trusting AI drafts, give the drafter a short description of the real product, such as the screens, the users, and what exists today. Then check each draft against that description. Next step for this demo: add a product-context section to the prompts.

## D4. Keep secrets in one git-ignored settings file, not in the terminal (Dec 21, 2026)

**What happened.** The Jira settings lasted only as long as the Git Bash window that set them. Each new window lost them, and the app quietly fell back to simulated Jira keys (SIM-1). We first noticed when an approved epic showed "simulated, Jira not connected" instead of a real key. We then moved the settings into a `.env` file that Git ignores, and the app reads it at startup. Notepad also saved a copy named `.env.txt` once, which had to be deleted.

**What it teaches.** Hidden fallbacks are risky. A demo that quietly simulates when a setting is missing can look successful while creating nothing real. Visible labels like "simulated, Jira not connected" caught it in one glance.

**PM takeaway.** Ask for a clear label on every step that says whether it was real or simulated, and where its settings come from. Keep secrets in one ignored file, check that it is ignored before the first commit, and watch for copies created by accident, such as `.env.txt`.

## D5. Know which changes need a restart, and keep work across restarts (Dec 21, 2026)

**What happened.** We restarted the app many times, and each restart wiped the runs in progress. We also assumed a restart was needed after every edit. In practice:

- Edits to the Flow Page (HTML) need only a browser refresh, because the page is read from disk on each visit.
- Edits to Python code are picked up automatically by `--reload`, which restarts the app for you.
- Edits to the `.env` settings file need a restart, because they're read only at startup.
- Anything held in memory, such as runs in progress, is lost on every restart.

**What it teaches.** Restarts are cheap to avoid once you know which changes need them. The costly part is state held only in memory, and the fix is to save state where a restart can't erase it.

**PM takeaway.** Before a demo or test, ask what kind of change was made and what a restart would destroy. Treat "what survives a restart?" as a requirement, not an afterthought. As a consultant, I should name these nuances up front, before you spend time on a workaround.


## D6. Use AI for judgment, and code for rules that must never bend (Dec 22, 2026)

**What happened.** The demo's AI can read the Flow Page and notice that the requested colour change is already there. It can then suggest a different colour and explain why. That is a judgment call, and AI is good at it. But the rule "do not create the same Jira epic twice" must hold every time, so the app blocks Jira in code when the PRD says the change is already on the page. The AI flags the problem, and the code enforces the stop.

**What it teaches.** AI is strong at reading messy context and suggesting a sensible next step. It is weak as the only guard on an action with real consequences, because its answer can vary from one run to the next.

**PM takeaway.** For each step, ask two questions. Does this need judgment on unclear input? Then AI fits. Does a wrong answer create a real-world side effect, such as a duplicate ticket, a merged change, or a deployment? Then put a rule in code, and let AI supply the explanation the rule displays.

## D7. Expect repeat requests, and decide what happens to them (Dec 22, 2026)

**What happened.** The demo's default requirement asked to change the grey "Not started" cards to amber. That change had already shipped in an earlier release. Running the same requirement again would have created duplicate Jira items and tried to change the page a second time. We added three layers: the Dev step proposes a different colour when the change is already present, the PRD step begins with a status line, and the Jira step refuses to create items when that status says the change is already there.

**What it teaches.** Real teams repeat requests all the time. A flow that has no answer for "already done" will quietly do the work twice. Once a requirement has shipped, its status should be checked before any new work starts.

**PM takeaway.** Add a "what if this already exists?" question to every requirement and every automated step. Decide the answer up front: skip, suggest an alternative, or stop and ask. Write it into the spec, not into the AI prompt alone.

## D8. A test that reads live content breaks when the content changes (Dec 22, 2026)

**What happened.** One test checked that a proposed edit matched the old colour code in the Flow Page. After the amber change was merged, that text no longer existed. The test passed on our computer, where the page was older, and failed on GitHub, where it was current. The continuous integration (CI) check on GitHub caught it before anything reached the server. The deploy step was skipped automatically.

**What it teaches.** Tests should check behaviour, not a snapshot of live content. When a test depends on a specific colour, sentence, or number, every legitimate change to that content becomes a broken test. A test that runs on a clean copy of the code, as GitHub does, also catches differences that a local copy hides.

**PM takeaway.** Ask the team to separate "the code works" from "the content is what we expect". Let the test pass when the behaviour is right, and make the content checks deliberate. Also trust a deploy pipeline that stops itself when a check fails. A skipped deploy is a good result.

## D9. The last part of a demo is access, not code (Dec 22, 2026)

**What happened.** The app worked on our computer long before it ran on the server. Getting it live took a password page in front of the app, a key that lets GitHub log in to the server, three GitHub secrets, and a rebuild with both configuration files named. Three small problems slowed the launch. The first start skipped the password file, which left the page open until we fixed the start command. A copied key picked up Windows line endings and was unreadable on the server. A secret name was typed with a stray space.

**What it teaches.** Most of the effort in a real release is in access, secrets, and configuration, not in features. Each failure was a single character or a missing name, and each one showed up as a clear error in a log.

**PM takeaway.** Plan time for access and configuration when you estimate a launch. Keep a short checklist of every secret, its name, and where it lives, and never paste a secret into a chat or a document. When a deploy fails, read the first red line of its log before you change anything.

## D10. Our app has its own API, and it calls three others (Dec 22, 2026)

**What happened.** The flow page does not talk to Jira, GitHub, or Anthropic directly. It calls a small API that we built into the app: start a run, advance a step, approve a step. FastAPI generates the `/docs` page that lists those actions. The app then calls three existing APIs, each with its own key: Jira's API to create epics and stories, GitHub's API to create branches, commits, pull requests, read test and deploy results, and merge, and Anthropic's API to write the drafts. We did not use MCP, which is a separate way for AI tools to connect. Every call here is a plain HTTPS request, and every key lives only in the server's settings file, so neither the browser nor the chat ever sees one.

**What it teaches.** Most business automation is one team's API calling other teams' APIs, with the key as the permission boundary. The screen stays simple because the app's own API holds the rules, such as the duplicate-change guard and the approval checks, in one place.

**PM takeaway.** For each integration, write down four things: which system, what it lets the product do, which key, and who can revoke it. Keep keys on the server and out of screens and documents. Put the business rules in your own API layer, not in the screen, so every caller gets the same behaviour.

## D11. AI output must be in a format the code can read (Dec 22, 2026)

**What happened.** The first stories draft came back with bold headings, such as "**Story 1: ...**" followed by "**As a**" on its own line. The app split stories at the "As a" line and took each title from the first line of its block. The result was three Jira titles that read "As a flow board user," for two of the stories. The fix had two parts: the instructions now ask for a plain "Story N:" line with no bold or headings, and the app starts each story at its "Story N:" line. We tested the fix on the old draft and on the new format before it reached the server.

**What it teaches.** An AI reply is text, and the code downstream is a parser. When the parser depends on a shape the AI does not always produce, the output looks right to a reader and breaks in the system. Specifying the exact format in the prompt and making the parser accept it is the fix.

**PM takeaway.** Whenever AI output feeds a system, such as Jira, a database, or a pull request, write the required format into the spec and test it with a sample from the AI before going live. Then check the real output in the destination system, not only in the chat panel. A clean screen can hide wrong titles.

## D12. Who tests the change? Automated tests are the gate, and a gate can block for the wrong reason (Dec 22, 2026)

**What happened.** When the flow updated the branch, GitHub Actions ran the test suite on its own servers: 67 automatic tests from the `tests/` folder, configured in `.github/workflows/ci.yml`. Nobody ran them by hand, and the AI did not check its own work. The app only read the result GitHub reported, and the panel links to that exact run, so anyone can open it and see each test. The first run failed. One test looked for the old amber colour in the page, and the change had just removed that colour. The test was blocking a correct change for the wrong reason. It was the same kind of mistake as lesson D8, and it came back because we had fixed only that one test and not the pattern behind it. We changed the test to look for text that stays on the page, confirmed it passed with both the old and the new colour, and the gate then approved the branch.

**What it teaches.** An automated test is only as good as what it checks. A test that depends on content that is meant to change will fail on good work, and a failing gate can look like the system working when the test itself is wrong. You need both kinds of check: the gate that stops bad work, and a review of why the gate stopped.

**PM takeaway.** When the gate says no, ask two questions: is the change wrong, or is the test wrong? Keep a short list of checks that depend on live content, and review it whenever the content changes. Also make sure the team can see who ran each check and open the exact run, so the evidence is visible to anyone reviewing the work.
