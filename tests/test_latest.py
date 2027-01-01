import datetime
from types import SimpleNamespace

from freezegun import freeze_time

from ecmwf.opendata import Client

TEST_URL = "https://sites.ecmwf.int/repository/ecmwf-opendata/testing"


@freeze_time("2022-01-21t13:21:34Z")
def test_utc():
    assert datetime.datetime.utcnow() == datetime.datetime(2022, 1, 21, 13, 21, 34)


@freeze_time("2022-01-21T13:21:34Z")
def test_latest_00():
    client = Client(TEST_URL)
    date = client.latest(
        time=0,
        step=48,
        stream="oper",
        type="fc",
        levtype="sfc",
        param="2t",
        target="data.grib",
    )

    assert date == datetime.datetime(2022, 1, 20)


@freeze_time("2022-01-21T13:21:34Z")
def test_latest_06():
    client = Client(TEST_URL)
    date = client.latest(
        time=6,
        step=48,
        type="fc",
        levtype="sfc",
        param="2t",
        target="data.grib",
    )

    assert date == datetime.datetime(2022, 1, 20, 6)


@freeze_time("2022-01-21T13:21:34Z")
def test_latest_12():
    client = Client(TEST_URL)
    date = client.latest(
        time=12,
        step=48,
        type="fc",
        levtype="sfc",
        param="2t",
        target="data.grib",
    )

    assert date == datetime.datetime(2022, 1, 20, 12)


@freeze_time("2022-01-20T13:21:34Z")
def test_latest_18():
    client = Client(TEST_URL)
    date = client.latest(
        time=18,
        step=48,
        type="fc",
        levtype="sfc",
        param="2t",
        target="data.grib",
    )

    assert date == datetime.datetime(2022, 1, 19, 18)


@freeze_time("2022-01-22T22:00:00Z")
def test_latest_stops_at_first_missing_file():
    client = Client(TEST_URL)
    client._robust = lambda call: call
    seen = []

    def head(url, **kwargs):
        seen.append(url)
        # The newest forecast is published up to step 24.
        name = url.rsplit("/", 1)[-1]
        step = int(name.split("-")[1][:-1])
        missing = name.startswith("20220122180000") and step > 24
        return SimpleNamespace(status_code=404 if missing else 200)

    client.session = SimpleNamespace(head=head)
    steps = list(range(0, 97, 3))

    date = client.latest(type="fc", param="2t", step=steps)

    assert date == datetime.datetime(2022, 1, 22, 12)
    # Steps 0 to 24, the first missing step, then the whole earlier forecast.
    assert len(seen) == 9 + 1 + len(steps)
