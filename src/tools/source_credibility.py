from urllib.parse import urlparse

HIGH_CREDIBILITY_DOMAINS = {
    "nrel.gov",
    "energy.gov",
    "irena.org",
    "iea.org",
    "ipcc.ch",
    "ieee.org",
    "nature.com",
    "sciencedirect.com",
    "springer.com",
    "wiley.com",
    "tandfonline.com"
}

def assess_source_credibility(url):

    domain = urlparse(url).hostname

    if not domain:
        return {
            "score": 0.0,
            "level": "invalid",
            "reason": "Invalid domain"
        }

    domain = domain.lower().rstrip(".")

    # Check recognized domains
    for trusted_domain in HIGH_CREDIBILITY_DOMAINS:

        if (
            domain == trusted_domain
            or domain.endswith("." + trusted_domain)
        ):
            return {
                "score": 0.90,
                "level": "high",
                "reason": "Recognized research or official domain"
            }

    # Government domains
    if domain.endswith(".gov") or domain.endswith(".gov.in"):
        return {
            "score": 0.90,
            "level": "high",
            "reason": "Government domain"
        }

    # Educational domains
    if domain.endswith(".edu"):
        return {
            "score": 0.85,
            "level": "high",
            "reason": "Educational institution domain"
        }

    # Unverified domains
    return {
        "score": 0.40,
        "level": "unverified",
        "reason": "Domain not present in the recognized domain list"
    }