from __future__ import annotations

import asyncio
import sys

from codeforge.core.config import load_config
from codeforge.core.kernel import Kernel


def main() -> None:
    try:
        config = load_config({})
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    kernel = Kernel(config)
    asyncio.run(_async_main(kernel))


async def _async_main(kernel: Kernel) -> None:
    await kernel.boot()
    print("CodeForge v0.1.0 — ready (type /exit to quit)")
    try:
        while True:
            line = input(">>> ")
            if line.strip() == "/exit":
                break
            if line.strip():
                print(f"[echo] {line}")
    except (EOFError, KeyboardInterrupt):
        pass
    finally:
        await kernel.shutdown()


if __name__ == "__main__":
    main()
