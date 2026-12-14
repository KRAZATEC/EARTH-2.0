import sys

from fetch import download, urls

extras = {
    "income.json": "https://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?format=json&mrnev=1&per_page=400",
    "health.json": "https://api.worldbank.org/v2/country/all/indicator/SP.DYN.LE00.IN?format=json&mrnev=1&per_page=400",
    "ucdp.zip": "https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-251-csv.zip",
    "change.tif": "https://storage.googleapis.com/global-surface-water/downloads2021/change/change_110E_0Nv1_4_2021.tif",
}
extras.update(
    {
        code
        + ".json": f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period=2020&reporterCode={n}&flowCode=X&cmdCode=TOTAL&partner2Code=0&customsCode=C00&motCode=0&maxRecords=500"
        for code, n in [("IDN", 360), ("BRA", 76), ("JPN", 392), ("IND", 699)]
    }
)
urls.update(extras)
if __name__ == "__main__":
    import time

    for name in sys.argv[1:] or extras:
        if "comtradeapi" in extras[name]:
            time.sleep(20)
        download(name)
