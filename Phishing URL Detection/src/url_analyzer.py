
from pathlib import Path
from urllib.parse import urlparse
import ipaddress


# ============================================================
# PHISHLENS - URL FEATURE ANALYSER
# ============================================================

SHORTENING_SERVICES = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "is.gd",
    "buff.ly",
    "ow.ly",
    "tiny.cc",
    "cutt.ly",
    "rb.gy",
    "shorturl.at",
    "rebrand.ly",
}


URL_FEATURE_NAMES = [
    "having_IPhaving_IP_Address",
    "URLURL_Length",
    "Shortining_Service",
    "having_At_Symbol",
    "double_slash_redirecting",
    "Prefix_Suffix",
    "having_Sub_Domain",
    "port",
    "HTTPS_token",
]


def extract_url_features(url):
    """
    Extract nine URL characteristics for the PhishLens model.

    Dataset-style encoding:
        -1 = suspicious characteristic
         0 = intermediate characteristic, where applicable
         1 = ordinary characteristic

    Important:
        These rules must match the definitions used to create
        the model's training dataset. They are not a guarantee
        that a website is safe or malicious.
    """

    if not isinstance(url, str) or not url.strip():
        raise ValueError("Please provide a non-empty URL.")

    url = url.strip()

    if any(char.isspace() for char in url):
        raise ValueError("The URL must not contain spaces.")

    # Add a scheme when the user enters a bare hostname.
    if not url.lower().startswith(("http://", "https://")):
        url = "https://" + url

    try:
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower()
        explicit_port = parsed.port
    except ValueError as exc:
        raise ValueError(f"Invalid URL: {exc}") from exc

    if not hostname:
        raise ValueError("Could not identify a hostname in the URL.")

    # --------------------------------------------------------
    # 1. IP address in hostname
    # -1 = hostname is an IP address
    #  1 = hostname is not an IP address
    # --------------------------------------------------------

    try:
        ipaddress.ip_address(hostname)
        ip_address_feature = -1
    except ValueError:
        ip_address_feature = 1

    # --------------------------------------------------------
    # 2. URL length
    # Standard dataset-style thresholds:
    # -1 = shorter than 54 characters
    #  0 = 54 to 75 characters
    #  1 = longer than 75 characters
    # --------------------------------------------------------

    url_length = len(url)

    if url_length < 54:
        url_length_feature = -1
    elif url_length <= 75:
        url_length_feature = 0
    else:
        url_length_feature = 1

    # --------------------------------------------------------
    # 3. URL shortening service
    # --------------------------------------------------------

    shortener_feature = (
        -1 if hostname in SHORTENING_SERVICES else 1
    )

    # --------------------------------------------------------
    # 4. @ symbol in URL
    # --------------------------------------------------------

    at_symbol_feature = -1 if "@" in url else 1

    # --------------------------------------------------------
    # 5. Double slash redirecting
    # Look for an extra // after the protocol separator.
    # --------------------------------------------------------

    protocol_separator = url.find("://")
    remainder_start = protocol_separator + 3

    double_slash_feature = (
        -1 if "//" in url[remainder_start:] else 1
    )

    # --------------------------------------------------------
    # 6. Hyphen in hostname
    # --------------------------------------------------------

    prefix_suffix_feature = -1 if "-" in hostname else 1

    # --------------------------------------------------------
    # 7. Hostname dot count
    # This is a simple hostname-structure heuristic.
    # --------------------------------------------------------

    dot_count = hostname.count(".")

    if dot_count <= 1:
        subdomain_feature = 1
    elif dot_count == 2:
        subdomain_feature = 0
    else:
        subdomain_feature = -1

    # --------------------------------------------------------
    # 8. Explicit port
    # --------------------------------------------------------

    # 8. Explicit port
    standard_port = 80 if parsed.scheme.lower() == "http" else 443

    port_feature = (
        -1
        if explicit_port is not None and explicit_port != standard_port
        else 1
    )

    # 9. HTTPS token in hostname
    https_token_feature = (
        -1 if "https" in hostname else 1
    )

    features = {
        "having_IPhaving_IP_Address": ip_address_feature,
        "URLURL_Length": url_length_feature,
        "Shortining_Service": shortener_feature,
        "having_At_Symbol": at_symbol_feature,
        "double_slash_redirecting": double_slash_feature,
        "Prefix_Suffix": prefix_suffix_feature,
        "having_Sub_Domain": subdomain_feature,
        "port": port_feature,
        "HTTPS_token": https_token_feature,
    }

    # Ensure the extractor returns the expected nine features.
    if list(features.keys()) != URL_FEATURE_NAMES:
        raise RuntimeError("Unexpected URL feature names or order.")

    return features


# ============================================================
# COMMAND-LINE TEST
# ============================================================

if __name__ == "__main__":
    test_urls = [
        "https://example.com",
        "https://example.org",
        "https://www.python.org",
    ]

    print("=" * 60)
    print("PHISHLENS - URL FEATURE TEST")
    print("=" * 60)

    for url in test_urls:
        print(f"\nURL: {url}")

        try:
            features = extract_url_features(url)

            for feature_name, value in features.items():
                print(f"  {feature_name}: {value}")

            print(f"Total features extracted: {len(features)}")

        except (ValueError, RuntimeError) as error:
            print(f"ERROR: {error}")
