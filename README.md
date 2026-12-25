# Google Colab Local

An open source python CLI tool to run your local Python project on Google Colab effortlessly.
Use the compute of Google Colab instance with your local development environment.

## Setup (virtual environment)
From the project root, create and activate the virtual environment (the project uses `uv`):

```bash
uv sync                      # creates .venv and installs dependencies
source .venv/bin/activate    # activate the environment
```

Or with plain `venv`:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Generating Google Colab token
1. Go to [OAuth Playground](https://developers.google.com/oauthplayground)
2. Generate an access token with the Colab scope (`https://www.googleapis.com/auth/colaboratory`)
3. Copy the token and save it permanently to your bash profile (use `~/.zshrc` if you use zsh). Access tokens expire, so regenerate and update this line when needed:

```bash
echo 'export GOOGLE_COLAB_TOKEN="<insert token here>"' >> ~/.bashrc
source ~/.bashrc
```

## Getting your subscription
Google Colab has three subscription tiers: Free, Pro, and Pro+. You can compare the tiers and sign up for Pro or Pro+ at [colab.research.google.com/signup](https://colab.research.google.com/signup).

With the virtual environment activated (`source .venv/bin/activate`), get your tier with the CLI:

```bash
google-colab-local subscription
```

This prints your tier as `SUBSCRIPTION_TIER_FREE`, `SUBSCRIPTION_TIER_PRO`, or `SUBSCRIPTION_TIER_PRO_PLUS`. You can also call `get_subscription()` directly from `google_colab_local.colab_utils.info` in Python.

The helper calls the `get_subscription` tool on the Colab MCP endpoint (`https://colaboratory.googleapis.com/mcp`) using your bearer token.