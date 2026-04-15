from typing import List


def split_input_urls(input_urls: str, separator: str) -> List[str]:
    """
    Separa la columna input_urls en una lista limpia de URLs.
    """
    if not input_urls.strip():
        return []

    return [
        url.strip()
        for url in input_urls.split(separator)
        if url.strip()
    ]