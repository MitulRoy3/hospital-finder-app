#!/usr/bin/env python3
"""Download and cache Purulia OSM road network and hospital data."""

import os
import sys

from app.services.graph_service import graph_service


def main() -> None:
    if os.environ.get("USE_SAMPLE_DATA", "0") == "1":
        print("Using bundled sample Purulia network (USE_SAMPLE_DATA=1)")
        graph_service._create_sample_data()
    else:
        graph_service.download_and_cache()
    graph_service._build_node_lookup()
    graph_service.write_metadata()
    stats = graph_service.stats()
    print(
        f"Prepared data: {stats['node_count']} nodes, "
        f"{stats['edge_count']} edges, {stats['hospital_count']} hospitals"
    )


if __name__ == "__main__":
    main()
