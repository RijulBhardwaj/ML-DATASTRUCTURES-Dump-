# Security notice

An earlier version of this repository committed two credentials in plain text:

1. A **Pinecone API key** (`integrations/Pinecone.py`).
2. A **MySQL password** (`learning/databases/mysql_test.py`).

They have been removed from the current tree (code now reads `PINECONE_API_KEY` and `MYSQL_PASSWORD`
from the environment), but **they remain in git history and must be treated as compromised**.
Git history was deliberately not rewritten.

## Owner action required
- **Rotate (revoke and re-issue) the Pinecone API key** in the Pinecone console.
- **Change the MySQL password** on every server/account where it was used, and any other place the same password is reused.
- Optionally purge history later (`git filter-repo`) and force-push, but rotation is what actually protects you:
  forks, clones and caches may already hold the old values.

## Going forward
Keep secrets in environment variables or `.streamlit/secrets.toml` (git-ignored). Never commit `.env` files.
