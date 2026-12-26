import argparse
import json
import sys
from pathlib import Path

from requests import RequestException

from . import __version__
from .colab_utils import (
    create_folder as create_drive_folder,
    create_runtime,
    create_session,
    delete_runtime,
    delete_session,
    execute_code,
    get_runtime,
    get_subscription,
    list_runtime_specs,
    list_runtimes,
    list_sessions,
    upload_file as upload_drive_file,
)


def _cmd_subscription(args):
    return get_subscription()


def _cmd_list_runtimes(args):
    return list_runtimes()


def _cmd_list_runtime_specs(args):
    return list_runtime_specs()


def _cmd_get_runtime(args):
    return get_runtime(args.name)


def _cmd_create_runtime(args):
    runtime_spec = {
        "variant": args.variant,
        "accelerator": args.accelerator,
        "shape": args.shape,
    }
    return create_runtime(
        runtime_spec,
        runtime_id=args.runtime_id,
        request_id=args.request_id,
        version=args.version,
    )


def _cmd_delete_runtime(args):
    return delete_runtime(args.name, allow_missing=args.allow_missing)


def _cmd_list_sessions(args):
    return list_sessions(args.runtime)


def _cmd_create_session(args):
    return create_session(args.runtime, session_id=args.session_id)


def _cmd_delete_session(args):
    return delete_session(args.session)


def _cmd_execute_code(args):
    if args.file:
        if args.code is not None:
            raise ValueError("Provide either code or --file, not both")
        code = Path(args.file).read_text()
    elif args.code is not None:
        code = args.code
    else:
        raise ValueError("Provide code or --file")
    return execute_code(
        code,
        session=args.session,
        runtime=args.runtime,
        execution_id=args.execution_id,
    )


def _cmd_drive_upload_file(args):
    return upload_drive_file(
        args.path,
        parent_id=args.parent_id,
        title=args.title,
        content_mime_type=args.mime_type,
        disable_conversion_to_google_type=args.no_convert,
    )


def _cmd_drive_create_folder(args):
    return create_drive_folder(args.title, parent_id=args.parent_id)


def _print_result(result):
    if isinstance(result, str):
        print(result)
    else:
        print(json.dumps(result, indent=2))


def build_parser():
    parser = argparse.ArgumentParser(
        prog="google-colab-local",
        description="Google Colab local tooling",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--port", type=int, default=8888, help="Port to use")
    parser.add_argument("-v", "--verbose", action="store_true")

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser(
        "subscription",
        help="Print your Google Colab subscription tier",
    ).set_defaults(func=_cmd_subscription)

    subparsers.add_parser(
        "list-runtimes",
        help="List your Colab runtimes",
    ).set_defaults(func=_cmd_list_runtimes)

    subparsers.add_parser(
        "list-runtime-specs",
        help="List available runtime specs and eligibility",
    ).set_defaults(func=_cmd_list_runtime_specs)

    p = subparsers.add_parser(
        "get-runtime",
        help="Get a runtime (runtimes/{runtime_id})",
    )
    p.add_argument("name", help="Runtime name, e.g. runtimes/{runtime_id}")
    p.set_defaults(func=_cmd_get_runtime)

    p = subparsers.add_parser(
        "create-runtime",
        help="Create a runtime and wait until it's ready",
    )
    p.add_argument("--variant", default="VARIANT_CPU", help="Runtime variant")
    p.add_argument("--accelerator", default="NONE", help="Accelerator, e.g. T4, L4, A100 or NONE")
    p.add_argument("--shape", default="SHAPE_STANDARD", help="Runtime shape")
    p.add_argument("--runtime-id", help="Optional runtime ID")
    p.add_argument("--request-id", help="Optional UUID4 request ID")
    p.add_argument("--version", help="Optional runtime image version")
    p.set_defaults(func=_cmd_create_runtime)

    p = subparsers.add_parser(
        "delete-runtime",
        help="Delete a runtime and everything on it",
    )
    p.add_argument("name", help="Runtime name, e.g. runtimes/{runtime_id}")
    p.add_argument(
        "--allow-missing",
        action="store_true",
        help="Succeed if the runtime does not exist",
    )
    p.set_defaults(func=_cmd_delete_runtime)

    p = subparsers.add_parser(
        "list-sessions",
        help="List open sessions on a runtime",
    )
    p.add_argument("runtime", help="Runtime name, e.g. runtimes/{runtime_id}")
    p.set_defaults(func=_cmd_list_sessions)

    p = subparsers.add_parser(
        "create-session",
        help="Open a session on a runtime",
    )
    p.add_argument("runtime", help="Runtime name, e.g. runtimes/{runtime_id}")
    p.add_argument("--session-id", help="Optional session ID")
    p.set_defaults(func=_cmd_create_session)

    p = subparsers.add_parser(
        "delete-session",
        help="Close a session",
    )
    p.add_argument(
        "session",
        help="Session name, e.g. runtimes/{runtime_id}/sessions/{session_id}",
    )
    p.set_defaults(func=_cmd_delete_session)

    p = subparsers.add_parser(
        "execute-code",
        help="Run Python code in a Colab session or runtime",
    )
    p.add_argument("code", nargs="?", help="Python source to execute")
    p.add_argument("-f", "--file", help="Read Python source from this file")
    target = p.add_mutually_exclusive_group(required=True)
    target.add_argument("--session", help="Session to run in")
    target.add_argument("--runtime", help="Runtime to run in a new session")
    p.add_argument("--execution-id", help="Optional UUID execution ID")
    p.set_defaults(func=_cmd_execute_code)

    p = subparsers.add_parser(
        "drive-upload-file",
        help="Upload a local file to Google Drive (optional)",
    )
    p.add_argument("path", help="Path to the local file to upload")
    p.add_argument("--parent-id", help="ID of the parent folder (defaults to My Drive root)")
    p.add_argument("--title", help="Title in Drive (defaults to the filename)")
    p.add_argument("--mime-type", help="Content MIME type (auto-detected if omitted)")
    p.add_argument(
        "--no-convert",
        action="store_true",
        help="Keep the original MIME type instead of converting to a Google type",
    )
    p.set_defaults(func=_cmd_drive_upload_file)

    p = subparsers.add_parser(
        "drive-create-folder",
        help="Create a folder in Google Drive (optional)",
    )
    p.add_argument("title", help="Name of the folder to create")
    p.add_argument("--parent-id", help="ID of the parent folder (defaults to My Drive root)")
    p.set_defaults(func=_cmd_drive_create_folder)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.verbose:
        print(f"Starting google-colab-local on port {args.port}...")

    if not hasattr(args, "func"):
        # TODO: put your project's real logic here
        print("google-colab-local is running")
        return

    try:
        result = args.func(args)
    except (RuntimeError, ValueError, RequestException, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    _print_result(result)


if __name__ == "__main__":
    main()
