"""Enable ``python -m civos`` to invoke the CLI."""

from civos.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
