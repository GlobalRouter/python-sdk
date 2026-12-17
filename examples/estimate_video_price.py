from __future__ import annotations

import os
import sys

from globalrouter import GlobalRouter


def main() -> int:
    api_key = os.environ.get("GLOBALROUTER_API_KEY", "").strip()
    model = os.environ.get("GLOBALROUTER_VIDEO_MODEL", "").strip()
    resolution = os.environ.get("GLOBALROUTER_VIDEO_RESOLUTION", "").strip()
    strategy = os.environ.get("GLOBALROUTER_ROUTING_STRATEGY", "").strip() or None
    if not api_key or not model or not resolution:
        print(
            "Set GLOBALROUTER_API_KEY, GLOBALROUTER_VIDEO_MODEL, and "
            "GLOBALROUTER_VIDEO_RESOLUTION.",
            file=sys.stderr,
        )
        return 2

    with GlobalRouter(api_key=api_key) as client:
        estimate = client.videos.estimate_price(
            model,
            resolution,
            routing_strategy=strategy,
        )
    print(
        f"estimated_unit_price={estimate.estimated_unit_price} billing_unit={estimate.billing_unit}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
