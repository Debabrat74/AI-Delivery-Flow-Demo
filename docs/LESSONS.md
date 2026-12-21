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

