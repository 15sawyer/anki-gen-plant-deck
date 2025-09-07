import requests

BASE_URL = "https://api.gbif.org/v1"

def get_taxon_key(scientific_name: str, alternate_names: list[str] = []) -> int:
    """Resolve Latin taxon name to a GBIF usageKey (species ID)."""
    url = f"{BASE_URL}/species/match"
    for name in [scientific_name] + alternate_names:
        params = {"name": name}
        r = requests.get(url, params=params)
        r.raise_for_status()
        data = r.json()
        if "usageKey" in data:
            return data["usageKey"]
    raise ValueError(f"No match found for '{scientific_name}'")

def get_images(scientific_name: str, limit: int = 5, alternate_names: list[str] = []) -> list[str]:
    """Get image URLs for a given scientific name."""
    key = get_taxon_key(scientific_name, alternate_names)
    url = f"{BASE_URL}/occurrence/search"
    params = {
        "taxonKey": key,
        "mediaType": "StillImage",
        "limit": limit
    }
    r = requests.get(url, params=params)
    r.raise_for_status()
    data = r.json()

    images = []
    for rec in data.get("results", []):
        media = rec.get("media", [])
        for m in media:
            if m.get("type") == "StillImage" and "identifier" in m:
                images.append(m["identifier"])
    return images

# Example usage
if __name__ == "__main__":
    plant = "Salix alba L."  # common dandelion
    images = get_images(plant, limit=3)
    print(f"Images for {plant}:")
    for img in images:
        print(img)
