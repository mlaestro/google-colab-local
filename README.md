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

## Generating Google Colab MCP token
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

## CLI commands
All Colab MCP tools are available as `google-colab-local` subcommands:

| Command | Description |
|---|---|
| `google-colab-local subscription` | Print your subscription tier |
| `google-colab-local list-runtimes` | List your runtimes |
| `google-colab-local list-runtime-specs` | List runtime specs and eligibility |
| `google-colab-local get-runtime <name>` | Get a runtime (`runtimes/{runtime_id}`) |
| `google-colab-local create-runtime [--variant ...] [--accelerator ...] [--shape ...] [--runtime-id ...] [--request-id ...] [--version ...]` | Create a runtime and wait until it's ready |
| `google-colab-local delete-runtime <name> [--allow-missing]` | Delete a runtime and everything on it |
| `google-colab-local list-sessions <runtime>` | List open sessions on a runtime |
| `google-colab-local create-session <runtime> [--session-id ...]` | Open a session and print its name |
| `google-colab-local delete-session <session>` | Close a session |
| `google-colab-local execute-code <code> --session <session>` or `--runtime <runtime>` | Run Python code; use `-f/--file` to read code from a file |

`create-runtime` defaults to `--variant VARIANT_CPU --accelerator NONE --shape SHAPE_STANDARD`; pick an eligible spec from `list-runtime-specs` for GPUs/TPUs. Most commands print JSON so output can be piped or scripted.

```bash
google-colab-local list-runtime-specs
google-colab-local create-runtime --variant VARIANT_CPU --accelerator NONE --shape SHAPE_STANDARD
google-colab-local list-runtimes
google-colab-local get-runtime runtimes/<runtime_id>
google-colab-local create-session runtimes/<runtime_id>
google-colab-local execute-code "print('hello')" --session runtimes/<runtime_id>/sessions/<session_id>
google-colab-local execute-code --file train.py --runtime runtimes/<runtime_id>
google-colab-local list-sessions runtimes/<runtime_id>
google-colab-local delete-session runtimes/<runtime_id>/sessions/<session_id>
google-colab-local delete-runtime runtimes/<runtime_id>
```

## Python helpers
Every Colab MCP tool is available as a helper function importable from `google_colab_local.colab_utils`, using the same `GOOGLE_COLAB_TOKEN` authentication:

| MCP tool | Helper | Description |
|---|---|---|
| `get_subscription` | `get_subscription()` | Return the subscription tier string |
| `list_runtime_specs` | `list_runtime_specs()` | List runtime specs and whether you are eligible for each |
| `list_runtimes` | `list_runtimes()` | List your runtimes |
| `get_runtime` | `get_runtime(name)` | Get a runtime, e.g. `runtimes/{runtime_id}` |
| `create_runtime` | `create_runtime(runtime_spec, runtime_id=None, request_id=None, version=None)` | Create a runtime and wait until it's ready; `request_id` defaults to a new UUID4 |
| `delete_runtime` | `delete_runtime(name, allow_missing=False)` | Delete a runtime and everything on it |
| `list_sessions` | `list_sessions(runtime)` | List open sessions on a runtime |
| `create_session` | `create_session(runtime, session_id=None)` | Open a session and return its name |
| `delete_session` | `delete_session(session)` | Close a session |
| `execute_code` | `execute_code(code, session=None, runtime=None, execution_id=None)` | Run Python in a session or runtime; pass exactly one of `session` or `runtime` |

`runtime_spec` is the `key` from an eligible spec returned by `list_runtime_specs()`, e.g. `{"variant": "VARIANT_CPU", "accelerator": "NONE", "shape": "SHAPE_STANDARD"}`. For session runs, `execute_code` generates a UUID4 `executionId` when you don't pass one, so the call can be retried safely.

Example:

```python
from google_colab_local.colab_utils import (
    create_runtime,
    create_session,
    delete_runtime,
    delete_session,
    execute_code,
    list_runtime_specs,
)

specs = list_runtime_specs()
spec = next(s["key"] for s in specs if s["eligible"])
runtime = create_runtime(spec)
runtime_name = runtime["name"]

session = create_session(runtime_name)
result = execute_code("x = 40\nx + 2", session=session)
print(result["stdout"], result["result"], result["executionError"])

delete_session(session)
delete_runtime(runtime_name)
```

## Optional: Google Drive (Drive MCP)
The Google Drive commands are optional and only needed if you want to upload files to or create folders in Google Drive. They use the [Google Drive MCP server](https://developers.google.com/workspace/drive/api/reference/mcp) (`https://drivemcp.googleapis.com/mcp/v1`) and a separate `GOOGLE_DRIVE_TOKEN`, because the Colab token only grants Colab access.

Set up the Drive MCP server first (enable the Drive API and Drive MCP API, and select **Use this client for an AI-powered agent** on your OAuth client) by following [Configure the Drive MCP server](https://developers.google.com/workspace/drive/api/guides/configure-mcp-server). Then generate an access token for that client with a Drive scope (`https://www.googleapis.com/auth/drive.file` for files created by this app, or `https://www.googleapis.com/auth/drive` for full access) and save it permanently to your bash profile:

```bash
echo 'export GOOGLE_DRIVE_TOKEN="<insert drive token here>"' >> ~/.bashrc
source ~/.bashrc
```

### Drive CLI commands
With the virtual environment activated (`source .venv/bin/activate`):

| Command | Description |
|---|---|
| `google-colab-local drive-upload-file <path> [--parent-id ...] [--title ...] [--mime-type ...] [--no-convert]` | Upload a local file as a new Google Drive file |
| `google-colab-local drive-create-folder <title> [--parent-id ...]` | Create a folder in Google Drive |

By default the file/folder is created in My Drive root, the title is the local filename, and the content MIME type is detected from the filename. Use `--no-convert` to keep the original MIME type instead of converting content (for example `text/plain`) to a Google Workspace format. Both commands print the created file/folder metadata as JSON.

```bash
google-colab-local drive-create-folder experiments
google-colab-local drive-upload-file ./script.py --parent-id <folder_id>
google-colab-local drive-create-folder nested --parent-id <folder_id>
google-colab-local drive-upload-file ./data.csv --title "Training Data" --no-convert
```

### Drive Python helpers
The same functionality is available from `google_colab_local.colab_utils`:

```python
from google_colab_local.colab_utils import create_folder, upload_file

folder = create_folder("experiments")
drive_file = upload_file("script.py", parent_id=folder["id"])
print(drive_file["id"], drive_file.get("viewUrl"))
```

`upload_file(path, parent_id=None, title=None, content_mime_type=None, disable_conversion_to_google_type=False)` reads the local file and sends it to the Drive MCP `create_file` tool using base64 content. `create_folder(title, parent_id=None)` calls the same tool with the `application/vnd.google-apps.folder` MIME type.