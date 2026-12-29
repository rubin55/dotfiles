from http import HTTPStatus

from urllib3.util.retry import Retry

from beets.plugins import BeetsPlugin
from beetsplug._utils.musicbrainz import LimiterTimeoutSession, MusicBrainzAPI
from beetsplug._utils.requests import RateLimitAdapter, TimeoutAndRetrySession


class _BackoffRetry(Retry):
    # Wait on the first retry too; MusicBrainz rejects 0s retries with 503.
    def get_backoff_time(self) -> float:
        t = super().get_backoff_time()
        return self.backoff_factor if t == 0 and self.history else t


def _setup_adapter(self: TimeoutAndRetrySession) -> None:
    retry = _BackoffRetry(
        total=3,
        backoff_factor=2.0,
        backoff_jitter=0.5,
        backoff_max=20.0,
        status_forcelist=[
            HTTPStatus.INTERNAL_SERVER_ERROR,
            HTTPStatus.BAD_GATEWAY,
            HTTPStatus.SERVICE_UNAVAILABLE,
            HTTPStatus.GATEWAY_TIMEOUT,
            HTTPStatus.TOO_MANY_REQUESTS,
        ],
    )
    adapter = RateLimitAdapter(rate_limit=1.35, max_retries=retry)
    self.mount("https://", adapter)
    self.mount("http://", adapter)


def _create_session(self: MusicBrainzAPI) -> LimiterTimeoutSession:
    return LimiterTimeoutSession(
        per_second=min(self.rate_limit, 0.75),
        limit_statuses=(429, 503),
    )


class MBBackoffPlugin(BeetsPlugin):
    def __init__(self) -> None:
        super().__init__()
        TimeoutAndRetrySession.setup_adapter = _setup_adapter
        MusicBrainzAPI.create_session = _create_session
