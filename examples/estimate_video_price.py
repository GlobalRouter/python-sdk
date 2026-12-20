from __future__ import annotations

import os
import sys

from globalrouter import GlobalRouter


def main() -> int:
    api_key = os.environ.get("GLOBALROUTER_API_KEY", "").strip()
    model = os.environ.get("GLOBALROUTER_VIDEO_MODEL", "").strip() or None
    resolution = os.environ.get("GLOBALROUTER_VIDEO_RESOLUTION", "").strip() or None
    strategy = os.environ.get("GLOBALROUTER_ROUTING_STRATEGY", "").strip() or None
    if not api_key:
        print("Set GLOBALROUTER_API_KEY.", file=sys.stderr)
        return 2

    with GlobalRouter(api_key=api_key) as client:
        estimate = client.videos.estimate_price(
            model,
            resolution,
            routing_strategy=strategy,
        )
    for price in estimate.data:
        print(
            f"model={price.model} resolution={price.resolution} unit_price={price.unit_price} "
            f"estimated_unit_price={price.estimated_unit_price} billing_unit={price.billing_unit}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
