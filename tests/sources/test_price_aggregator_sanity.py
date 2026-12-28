import statistics

import pytest

from telliot_feeds.datafeed import DataFeed
from telliot_feeds.dtypes.datapoint import OptionalDataPoint
from telliot_feeds.pricing.price_service import WebPriceService
from telliot_feeds.pricing.price_source import PriceSource
from telliot_feeds.queries.price.spot_price import SpotPrice
from telliot_feeds.sources.price_aggregator import PriceAggregator


class _DummyPriceService(WebPriceService):
    """Minimal concrete service so PriceSource can be instantiated; never called (mocked)."""

    def __init__(self) -> None:
        super().__init__(name="Dummy Price Service", url="https://example.invalid")

    async def get_price(self, asset: str, currency: str) -> OptionalDataPoint[float]:
        return None, None


def _make_feed(n_sources: int):
    sources = [PriceSource(asset="oeth", currency="eth", service=_DummyPriceService()) for _ in range(n_sources)]
    agg = PriceAggregator(asset="oeth", currency="eth", algorithm="median", sources=sources)
    feed = DataFeed(query=SpotPrice(asset="OETH", currency="ETH"), source=agg)
    return feed, agg


@pytest.mark.asyncio
async def test_sanity_check_skips_outlier(mock_price_feed, caplog):
    """A source far from the consensus is skipped; the rest still aggregate."""
    feed, agg = _make_feed(3)
    agg.sanity_check_percent = 50.0
    mock_price_feed(feed, [1.0, 1.0, 0.0686])
    v, _ = await agg.fetch_new_datapoint()
    assert v == statistics.median([1.0, 1.0])
    assert "sources used in aggregate: 2" in caplog.text.lower()
    assert "sanity check skipping" in caplog.text.lower()


@pytest.mark.asyncio
async def test_sanity_check_two_source_disagreement(mock_price_feed, caplog):
    """Two sources disagreeing beyond the threshold are both skipped -> None."""
    feed, agg = _make_feed(2)
    agg.sanity_check_percent = 50.0
    mock_price_feed(feed, [0.0686, 1.0002])
    v, _ = await agg.fetch_new_datapoint()
    assert v is None
    assert "sanity check skipped every source" in caplog.text.lower()


@pytest.mark.asyncio
async def test_sanity_check_disabled_by_default(mock_price_feed, caplog):
    """With no threshold, behavior is unchanged: all sources aggregate."""
    feed, agg = _make_feed(2)
    mock_price_feed(feed, [0.0686, 1.0002])
    v, _ = await agg.fetch_new_datapoint()
    assert v == statistics.median([0.0686, 1.0002])
    assert "sources used in aggregate: 2" in caplog.text.lower()


@pytest.mark.asyncio
async def test_sanity_check_all_agree(mock_price_feed, caplog):
    """Sources within the threshold are all kept."""
    feed, agg = _make_feed(3)
    agg.sanity_check_percent = 10.0
    mock_price_feed(feed, [1.0, 1.001, 0.999])
    v, _ = await agg.fetch_new_datapoint()
    assert v == statistics.median([1.0, 1.001, 0.999])
    assert "sources used in aggregate: 3" in caplog.text.lower()
