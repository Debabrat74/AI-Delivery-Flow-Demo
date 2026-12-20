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

