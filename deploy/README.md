# Deploying the demo to the VPS

Address: https://aiflow.atarbabed.cloud (private: the Traefik password is added on the server).

One-time setup on the server (the owner runs these):

1. Clone the repo: `git clone https://github.com/Debabrat74/AI-Delivery-Flow-Demo.git /opt/aiflow`
2. Create `/opt/aiflow/.env` with the same keys as `.env.example`. Type the real values there. Never paste them in chat or commit them.
3. Create the password for the page: `htpasswd -nB yourname`. Then add a file `/opt/aiflow/deploy/docker-compose.override.yml` with a basic-auth label on the `aiflow` service. Double every `$` in the hash as `$$`. This file stays on the server only and is not committed.
4. Create a deploy-only SSH key. Put the public half in `~/.ssh/authorized_keys` on the server, and put the private half in the GitHub secret `DEPLOY_SSH_KEY`. Also add the secrets `DEPLOY_HOST` (the server address) and `DEPLOY_USER` (the login name).
5. First start: `cd /opt/aiflow && docker compose -f deploy/docker-compose.yml -f deploy/docker-compose.override.yml up -d --build`
   Always name both files. Naming only the first one skips the password page.

After this, each push to `main` runs the tests, and if they pass, deploys the new version.
