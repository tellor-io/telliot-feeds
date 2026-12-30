from telliot_feeds.datafeed import DataFeed
from telliot_feeds.queries.price.spot_price import SpotPrice
from telliot_feeds.sources.price.spot.coinmarketcap import CoinMarketCapSpotPriceSource
from telliot_feeds.sources.price.spot.coinpaprika import CoinpaprikaSpotPriceSource
from telliot_feeds.sources.price_aggregator import PriceAggregator


oeth_eth_median_feed = DataFeed(
    query=SpotPrice(asset="OETH", currency="ETH"),
    source=PriceAggregator(
        asset="oeth",
        currency="eth",
        algorithm="median",
        sources=[
            CoinMarketCapSpotPriceSource(asset="oeth", currency="eth"),
            CoinpaprikaSpotPriceSource(asset="oeth-origin-ether", currency="eth"),
        ],
    ),
)
