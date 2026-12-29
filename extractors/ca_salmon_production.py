"""Statistics Canada 32-10-0107-01. All farmed salmon, not Atlantic-only."""

from io import BytesIO
from zipfile import ZipFile

import pandas as pd
import requests

if __package__:
    from .import_utils import save_dataset
else:
    from import_utils import save_dataset

URL = "https://www150.statcan.gc.ca/n1/tbl/csv/32100107-eng.zip"
FILE = "CA_SALMON_PRODUCTION_ANNUAL.csv"


def parse(data):
    selection = data.loc[
        (data.VECTOR == "v110490")
        & (data.GEO == "Canada")
        & (data["Finfish and shellfish"] == "Salmon")
        & (data.UOM == "Tonnes")
        & (data.SCALAR_FACTOR == "units")
    ].sort_values("REF_DATE")
    years = selection.REF_DATE.astype(int)
    if selection.empty or years.tolist() != list(range(1991, years.max() + 1)):
        raise ValueError("Incomplete Canadian salmon history")
    if selection.VALUE.isna().any() or (selection.VALUE < 0).any():
        raise ValueError("Unavailable salmon production")
    return pd.DataFrame(
        {
            "date": years.astype(str) + "-12-31",
            "production_t": selection.VALUE,
            "provisional": selection.SYMBOL.eq("p").astype(int),
        }
    )


def run():
    response = requests.get(URL, timeout=60)
    response.raise_for_status()
    with ZipFile(BytesIO(response.content)) as archive:
        with archive.open("32100107.csv") as file:
            result = parse(pd.read_csv(file))
    save_dataset(result, FILE, index=False)
    return result


if __name__ == "__main__":
    run()
