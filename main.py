import src.data as data
import src.ai as ai
import src.gbif as gbif
import src.gen_deck as gen_deck

import os
from dotenv import load_dotenv
import traceback

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY not set in environment variables")

csv_file = "west_austria.csv"
json_file = "west_austria.json"

output_dir = "output"
images_dir = output_dir + "/images"

def fill_missing_data(d):
    prompt = """
    Bitte fülle das folgende JSON mit den fehlenden Daten aus. Das fertige JSON sollte
    jedem Taxon einen deutschen Namen, die Familie (in Deutsch) und einen interessanten Fakt zuweisen.
    """
    worker = ai.AiWorker(api_key, prompt)

    for i in range(len(d)):
        taxon = d[i]
        print(f"Filling missing data for {taxon['taxon']} ({i+1}/{len(d)})...")
        if taxon["family_german"] and taxon["german_name"] and taxon["interesting_fact"]:
            print(f"Skipping {taxon['taxon']} because it already has all data.")
            continue
        result = worker.query(taxon)
        if set(taxon.keys()) != set(result.keys()):
            raise Exception("The output JSON object does not have the expected keys. Expected keys: " +
                str(taxon.keys()) + ", got: " + str(result.keys()))
        d[i] = result

def get_images_urls(d, skip_existing=True):
    for i, taxon in enumerate(d):
        print(f"Getting images for {taxon['taxon']} ({i+1}/{len(d)})...")
        if skip_existing and taxon["images"]:
            print(f"Skipping {taxon['taxon']} because it already has images.")
            continue
        # Some plants have alternate names because the original taxon cannot be found in GBIF
        # E.g. "Stellaria media agg." -> "Stellaria media"
        image_urls = gbif.get_images(taxon["taxon"], limit=5, alternate_names=taxon.get("alternate_names", []))
        taxon["images"] = image_urls
        print(f"Found {len(image_urls)} images.")

def download_images(skip_existing=True):
    d = data.load_json_data(json_file)
    for i, taxon in enumerate(d):
        print(f"Downloading images for {taxon['taxon']} ({i+1}/{len(d)})...")
        data.download_images(taxon["images"], images_dir, taxon["taxon"], skip_existing=skip_existing)

def generate_deck():
    d = data.load_json_data(json_file)
    gen_deck.generate_deck(d, images_dir, output_dir)


def main():
    if not os.path.exists(json_file):
        d = data.load_csv_data(csv_file)
    else:
        d = data.load_json_data(json_file)
    try:
        print(f"Loaded {len(d)} entries.")
        print("Filling missing data...")
        fill_missing_data(d)
        print("Getting image URLs...")
        get_images_urls(d)
        print("Saving progress...")
        data.save_json_data(d, json_file)
        print("Downloading images...")
        download_images()
        print("Generating deck...")
        generate_deck()
        print("Done.")
    except KeyboardInterrupt:
        print("Interrupted by user. Saving progress...")
        data.save_json_data(d, json_file)
    except Exception as e:
        traceback.print_exc()
        print(f"Error: {e}. Saving progress...")
        data.save_json_data(d, json_file)

if __name__ == "__main__":
    main()
