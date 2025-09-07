import os
import genanki
from . import data

# Hardcoded IDs
MODEL_ID = 1942985684
DECK_ID = 1237185641

# A Model defines the fields and cards for a type of Note
plant_model = genanki.Model(
  MODEL_ID,
  'Simple Model with Media',
  fields=[
    {'name': 'Image'},
    {'name': 'GermanAnswer'},
    {'name': 'LatinAnswer'},
    {'name': 'Fact'},
  ],
  templates=[
    {
      'name': 'Card 1',
      'qfmt': '{{Image}}',
      'afmt': '{{FrontSide}}<hr id="answer"><b>{{GermanAnswer}}</b><br>{{LatinAnswer}}<br><i>{{Fact}}</i>',
    },
  ])


def generate_deck(taxon_data: list[dict], images_dir: str, output_dir: str):

    my_deck = genanki.Deck(DECK_ID, 'Plant Deck')

    # my_note = genanki.Note(
    #   model=plant_model,
    #   fields=['Capital of Argentina', 'Buenos Aires'])

    media_files = []

    for i, taxon in enumerate(taxon_data):
        print(f"Processing {taxon['taxon']} ({i+1}/{len(taxon_data)})...")
        images = data.get_images_for_taxon(taxon['taxon'], images_dir)
        if not images:
            raise Exception(f"No images found for {taxon['taxon']}, cannot continue.")
        for image_path in images:
            print(f"  Adding image {image_path}...")
            image_file = os.path.basename(image_path)
            media_files.append(image_path)
            note = genanki.Note(
                model=plant_model,
                fields=[f'<img src="{image_file}">', f"{taxon['german_name']} ({taxon['family_german']})", f"{taxon['taxon']} ({taxon['family']})", taxon['interesting_fact']]
            )
            my_deck.add_note(note)

    pak = genanki.Package(my_deck)
    pak.media_files = media_files
    os.makedirs(output_dir, exist_ok=True)
    pak.write_to_file(output_dir + '/output.apkg')

