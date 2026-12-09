# Local Dev Environment Setup
1. Install Python 3.11 and Git. On Mac use Homebrew: `brew install python@3.11 git`.
2. Clone the repo: `git clone git@github.com:acme/platform.git`.
3. Create a virtualenv: `python -m venv venv && source venv/bin/activate`.
4. Install dependencies: `pip install -r requirements.txt`.
5. Copy `.env.example` to `.env` and ask your buddy for the staging keys.
6. Run `make test` — all tests must pass before you start.
Troubleshooting: on Apple Silicon (M1/M2) if `psycopg2` fails to build, run `brew install postgresql` then `pip install psycopg2-binary`.
