# AI Delivery Flow Demo

A concept prototype of how a software change moves from a business requirement to a live rollout. A person approves every step, and AI drafts the documents where it helps. The goal is to show how product management, Jira-style planning, GitHub workflows, and API design fit together.

This is a demo, not a production system. It's built to be read, explored, and understood quickly.

## The flow

Every arrow waits for a person to approve the step before the next one starts.

```mermaid
flowchart TD
  subgraph ROW1["Plan and build"]
    direction LR
    R["1. Requirement<br/>(person writes it)"]:::human
    P["2. PRD<br/>(AI drafts)"]:::ai
    E["3. Jira epic<br/>(AI drafts)"]:::ai
    S["4. Jira stories + test conditions<br/>(AI drafts)"]:::ai
    D["5. Dev: small code change<br/>(AI proposes)"]:::ai
    PR["6. Pull request<br/>(AI drafts)"]:::ai
    R --> P --> E --> S --> D --> PR
  end
  subgraph ROW2["Test, release, and roll out"]
    direction LR
    T["7. Tests run<br/>(GitHub Actions)"]:::tool
    M["8. Merge<br/>(person approves)"]:::human
    CI["9. CI<br/>(GitHub Actions)"]:::tool
    CD["10. CD: deploy<br/>(GitHub Actions)"]:::tool
    RO["11. Rollout<br/>(person approves)"]:::human
    T --> M --> CI --> CD --> RO
  end
  PR -->|"continues on the next row"| T
  classDef ai fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
  classDef tool fill:#e5e7eb,stroke:#6b7280,color:#111827
  classDef human fill:#dcfce7,stroke:#15803d,color:#14532d
```

Blue stages are drafted by AI. Grey stages are done by tools. Green stages need a person.

## Design choices

- **Human approval at every step.** The AI proposes, and a person decides. Nothing moves forward on its own.
- **No skipping steps.** The API enforces the order, so a run can't jump ahead or approve a step that hasn't happened yet.
- **AI drafts only what it's good at.** Writing a PRD or test conditions is language work. Rules, such as the order of stages, stay in plain code.
- **Tests run without the AI.** The test suite never calls the AI, so it's fast, free, and repeatable.

## Try it

You need Python 3.12 or newer.

```
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open two pages in your browser:

- http://127.0.0.1:8000/ is the visual flow. Start a run, run each step, and approve it.
- http://127.0.0.1:8000/docs is the API page, for trying each endpoint directly.

To get real AI drafts, set `ANTHROPIC_API_KEY` in your terminal before you start the app. Without it, each AI step returns a clearly labeled placeholder.

To run the tests:

```
pytest
```

## API

| Method | Path | What it does |
|---|---|---|
| POST | `/runs` | Start a run with a business requirement |
| GET | `/runs/{id}` | See the run's status and each step's output |
| POST | `/runs/{id}/advance` | Run the next step |
| POST | `/runs/{id}/approve` | Approve the step that just ran |
| GET | `/health` | Check that the service is up |

## Status

What's real today:
- The API, the stage rules, and the approval gates.
- AI drafts for the PRD, epic, stories, code change, and pull request, when an API key is set.
- Tests on every push, run by GitHub Actions.

What's simulated for now:
- Jira tickets, which are only stored in the run.
- Pull requests, branches, and merges on GitHub.
- Deployment and rollout.

Planned next:
- A simple visual page that shows the flow and each step's status.
- Real Jira tickets through the Jira API.
- Real branches and pull requests on GitHub.
- A rollout to a demo server, after approval.

## Not for production

There's no login yet, so this should not be exposed publicly for long. It's a concept prototype, and it's meant to be read and explained.
