from src.tools.source_credibility import assess_source_credibility

test_urls = [
    "https://www.nrel.gov/research/",
    "https://www.ieee.org/",
    "https://www.geosynsolar.com/blog/environmental-benefits-of-solar-energy",
    "https://example.com/article",
    "invalid-url"
]

for url in test_urls:
    result = assess_source_credibility(url)
    
    print(f"\nURL: {url}")
    print(f"Score: {result['score']}")
    print(f"Level: {result['level']}")
    print(f"Reason: {result['reason']}")
