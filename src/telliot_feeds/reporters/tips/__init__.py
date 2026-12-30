import logging
from typing import Optional

from eth_utils import to_checksum_address
from multicall.constants import MULTICALL2_ADDRESSES
from multicall.constants import MULTICALL3_ADDRESSES
from multicall.constants import Network
from multicall.constants import NO_STATE_OVERRIDE

from telliot_feeds.queries.query_catalog import query_catalog

logger = logging.getLogger(__name__)


# add testnet support for multicall that aren't avaialable in the package
def add_multicall_support(
    network: str,
    network_id: int,
    state_override: bool = True,
    multicall2_address: Optional[str] = None,
    multicall3_address: Optional[str] = None,
) -> None:
    """Add support for a network that doesn't have multicall support in the package"""
    if not hasattr(Network, network):
        setattr(Network, network, network_id)
        attr = getattr(Network, network)
        if not state_override:
            # Gnosis chain doesn't have state override so we need to add it
            # to the list of chains that don't have state override in the package
            # to avoid errors
            if isinstance(NO_STATE_OVERRIDE, set):
                NO_STATE_OVERRIDE.add(attr)
            else:
                # Some versions of multicall define NO_STATE_OVERRIDE as a list
                if attr not in NO_STATE_OVERRIDE:
                    NO_STATE_OVERRIDE.append(attr)
        if multicall2_address and multicall2_address != "0x":
            MULTICALL2_ADDRESSES[attr] = to_checksum_address(multicall2_address)
        elif multicall3_address and multicall3_address != "0x":
            MULTICALL3_ADDRESSES[attr] = to_checksum_address(multicall3_address)
    else:
        logger.info(f"Network {network} already exists in multicall package")


add_multicall_support(
    network="Chiado",
    network_id=10200,
    state_override=False,
    multicall3_address="0x08e08170712c7751b45b38865B97A50855c8ab13",
)

add_multicall_support(
    network="Filecoin calibration Testnet",
    network_id=314159,
    state_override=False,
    multicall3_address="0xd0af7dcea1434e4fb77ac9769d4bac5fe713fd7f",
)

add_multicall_support(
    network="Filecoin",
    network_id=314,
    state_override=False,
    multicall3_address="0x08ba1ac7f15f2215f27b5403a89bed22ceb70cfb",
)

add_multicall_support(
    network="Mantle",
    network_id=5000,
    state_override=False,
    multicall3_address="0x5Dbd743481a4027d6632E169592860a1Ca38C637",
)

add_multicall_support(
    network="Polygon Amoy Testnet",
    network_id=80002,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="Optimism Sepolia Testnet",
    network_id=11155420,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="Arbitrum Sepolia Testnet",
    network_id=421614,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="Mantle Sepolia Testnet",
    network_id=5003,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="Base Sepolia Testnet",
    network_id=84532,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="Fraxtal Testnet",
    network_id=2522,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="Fraxtal Mainnet",
    network_id=252,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="bob",
    network_id=60808,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="BOB Sepolia",
    network_id=808813,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

add_multicall_support(
    network="Base",
    network_id=8453,
    state_override=False,
    multicall3_address="0xcA11bde05977b3631167028862bE2a173976CA11",
)

CATALOG_QUERY_IDS = {query_catalog._entries[tag].query.query_id: tag for tag in query_catalog._entries}
CATALOG_QUERY_DATA = {query_catalog._entries[tag].query.query_data: tag for tag in query_catalog._entries}
# Query types whose feed builder has a generic source that can take any properly formatted
# inputs and return a price, unlike manual input sources that prompt user input. This allows
# tip listener to fetch prices when needing to check threshold conditions.
# (The Mimicry types were the only members; add new generic-source types here.)
TYPES_WITH_GENERIC_SOURCE: list[str] = []
