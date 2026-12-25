import argparse

from . import __version__


def main():
    parser = argparse.ArgumentParser(
        prog="google-colab-local",
        description="Google Colab local tooling",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("--port", type=int, default=8888, help="Port to use")
    parser.add_argument("-v", "--verbose", action="store_true")
    args = parser.parse_args()

    if args.verbose:
        print(f"Starting google-colab-local on port {args.port}...")

    # TODO: put your project's real logic here
    print("google-colab-local is running")


if __name__ == "__main__":
    main()