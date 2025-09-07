import csv
import json
import os
import shutil
import requests
import re
import tempfile
from PIL import Image

def load_csv_data(file_path):
    data = []
    with open(file_path, 'r', encoding='utf-8') as file:
        reader = csv.reader(file)
        next(reader)  # Skip header
        for row in reader:
            if len(row) >= 2:
                german_name = row[2] if len(row) > 2 else ''
                family_german = row[3] if len(row) > 3 else ''
                d = {
                    'taxon': row[0],
                    'family': row[1],
                    'german_name': german_name,
                    'family_german': family_german,
                    'interesting_fact': '',
                    'images': [],
                    'alternate_names': []
                }
                data.append(d)
    return data

def save_json_data(data, file_path):
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

def load_json_data(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        return json.load(file)

def download_images(image_urls: str, dir: str, taxon_name: str, skip_existing: bool = True):

    taxon_clean = get_clean_taxon_name(taxon_name)

    taxon_dir = os.path.join(dir, taxon_clean)
    if os.path.exists(taxon_dir) and os.listdir(taxon_dir):
        if skip_existing:
            print(f"Skipping {taxon_name} because directory already exists and is not empty.")
            return
        shutil.rmtree(taxon_dir)
    os.makedirs(taxon_dir, exist_ok=True)

    for i, url in enumerate(image_urls):
        try:
            response = requests.get(url)
            if response.status_code == 404:
                print(f"Image not found at {url}, skipping.")
                continue
            response.raise_for_status()
            with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
                tmp_file.write(response.content)
                tmp_file_path = tmp_file.name
                ext = get_image_ext(tmp_file_path)
                # NOTE: the image base name must be unique
                file_path = os.path.join(taxon_dir, f'{taxon_clean}_{i + 1}.{ext}')
                shutil.move(tmp_file_path, file_path)
            print(f"Downloaded {url} to {file_path}")
        except Exception as e:
            print(f"Failed to download {url}: {e}")
            shutil.rmtree(taxon_dir)
            raise e

def get_clean_taxon_name(taxon_name: str) -> str:
    taxon_clean = re.sub(r'\W+', ' ', taxon_name)
    taxon_clean = taxon_clean.replace(' ', '_')
    return taxon_clean.lower()

def get_image_ext(image_path: str) -> str:
    with Image.open(image_path) as img:
        if not img.format:
            raise ValueError(f"Could not determine image format for {image_path}")
        if img.format.lower() == 'jpeg':
            return 'jpg'
        return img.format.lower()

def get_images_for_taxon(taxon_name: str, dir: str) -> list[str]:
    taxon_clean = get_clean_taxon_name(taxon_name)
    taxon_dir = os.path.join(dir, taxon_clean)
    if not os.path.exists(taxon_dir):
        return []
    image_files = []
    for file in os.listdir(taxon_dir):
        if os.path.isfile(os.path.join(taxon_dir, file)):
            image_files.append(os.path.join(taxon_dir, file))
    return image_files
