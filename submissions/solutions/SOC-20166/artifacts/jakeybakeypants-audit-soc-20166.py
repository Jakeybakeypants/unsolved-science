import argparse
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen('https://api.openalex.org/works/https://doi.org/10.1111/ijag.12087', timeout=20) as response:
            work = json.load(response)
        assert 'https://doi.org/10.1111/ijag.12087'.lower() == work['doi'].lower()
        print(work["display_name"])


def family_count_bounds(grants, maximum_size):
    return (grants + maximum_size - 1) // maximum_size, grants


if __name__ == "__main__":
    check_source()
    grants = 12
    articles = 8
    one_per_family = tuple(range(grants))
    two_per_family = tuple(number // 2 for number in range(grants))
    counts = tuple(len(set(families)) for families in (two_per_family, one_per_family))
    assert counts == family_count_bounds(grants, 2) == (6, 12)
    assert counts[0] < articles < counts[1]
    print("Grant records:", grants, "| Article records:", articles, "| Family bounds:", counts)
