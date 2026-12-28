import asyncio
import statistics
from dataclasses import dataclass
from dataclasses import field
from typing import Callable
from typing import List
from typing import Literal
from typing import Optional
from typing import Tuple

from telliot_feeds.datasource import DataSource
from telliot_feeds.dtypes.datapoint import datetime_now_utc
from telliot_feeds.dtypes.datapoint import OptionalDataPoint
from telliot_feeds.pricing.price_source import PriceSource
from telliot_feeds.utils.log import get_logger


logger = get_logger(__name__)


@dataclass
class PriceAggregator(DataSource[float]):

    #: Asset
    asset: str = ""

    #: Currency of returned price
    currency: str = ""

    #: Callable algorithm that accepts an iterable of floats
    algorithm: Literal["median", "mean"] = "median"

    #: Private storage for actual algorithm function
    _algorithm: Callable[..., float] = field(default=statistics.median, init=False, repr=False)

    #: Data feed sources
    sources: List[PriceSource] = field(default_factory=list)

    #: Max percent deviation from the consensus before a source is skipped. None disables the sanity check.
    sanity_check_percent: Optional[float] = None

    def __post_init__(self) -> None:
        if self.algorithm == "median":
            self._algorithm = statistics.median
        elif self.algorithm == "mean":
            self._algorithm = statistics.mean

    def __str__(self) -> str:
        """Human-readable representation."""
        asset = self.asset.upper()
        currency = self.currency.upper()
        symbol = asset + "/" + currency
        return f"PriceAggregator {symbol} {self.algorithm}"

    async def update_sources(self) -> List[OptionalDataPoint[float]]:
        """Update data feed sources

        Returns:
            Dictionary of updated source values, mapping data source UID
            to the time-stamped answer for that data source
        """

        async def gather_inputs() -> List[OptionalDataPoint[float]]:
            sources = self.sources
            datapoints = await asyncio.gather(*[source.fetch_new_datapoint() for source in sources])
            return datapoints

        inputs = await gather_inputs()

        return inputs

    async def fetch_new_datapoint(self) -> OptionalDataPoint[float]:
        """Update current value with time-stamped value fetched from source"""
        datapoints = await self.update_sources()

        source_prices: List[Tuple[PriceSource, float]] = []
        for source, datapoint in zip(self.sources, datapoints):
            v, _ = datapoint  # Ignore input timestamps
            # Check for valid answers
            if v is not None and v == 0:
                logger.warning(f"A source is returning 0, returning None for {self}")
                return None, None
            if v is not None and isinstance(v, float):
                source_prices.append((source, v))

        if not source_prices:
            logger.warning(f"No prices retrieved for {self}.")
            return None, None

        if self.sanity_check_percent is not None:
            source_prices = self._sanity_check(source_prices)
            if not source_prices:
                logger.warning(f"Sanity check skipped every source for {self}; returning None.")
                return None, None

        # Run the algorithm on all valid prices
        prices = [v for _, v in source_prices]
        logger.info(f"Running {self.algorithm} on {prices}")
        result = self._algorithm(prices)
        datapoint = (result, datetime_now_utc())
        self.store_datapoint(datapoint)

        logger.info("Feed Price: {} reported at time {}".format(datapoint[0], datapoint[1]))
        logger.info("Number of sources used in aggregate: {}".format(len(prices)))

        return datapoint

    def _sanity_check(self, source_prices: List[Tuple[PriceSource, float]]) -> List[Tuple[PriceSource, float]]:
        """Drop sources whose price deviates from the consensus by more than sanity_check_percent."""
        if self.sanity_check_percent is None:
            return source_prices
        threshold = self.sanity_check_percent
        values = [v for _, v in source_prices]
        consensus = statistics.median(values)
        kept: List[Tuple[PriceSource, float]] = []
        for source, v in source_prices:
            deviation_pct = abs(v - consensus) / consensus * 100.0 if consensus else 0.0
            if deviation_pct > threshold:
                logger.warning(
                    "Sanity check skipping {} {} price {}: deviates {:.2f}% from consensus {} (threshold {}%)".format(
                        source.service.name,
                        source.asset,
                        source.currency,
                        v,
                        consensus,
                        threshold,
                    )
                )
            else:
                kept.append((source, v))
        return kept
