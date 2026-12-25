"""Console action for loading demo data."""

from certwatch.console.demo_seed_messages import LOADED_DEMO_DATA
from certwatch.services.demo_seed_service import DemoSeedService


def load_demo_data(demo_seed: DemoSeedService) -> None:
    result = demo_seed.load_demo_data()
    print(
        LOADED_DEMO_DATA.format(
            owner_count=result.owner_count,
            asset_count=result.asset_count,
            renewal_count=result.renewal_count,
        )
    )
