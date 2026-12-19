import json
from pathlib import Path
from datasets import load_dataset

# Each of the SkillSpan tag columns becomes one GLiNER label
# knowledge = the tools and technologies (e.g. Python, Docker, Selenium)
# skill = the activities (e.g. "design and implement complex end-to-end tests")
# (the label names are what GLiNER will be trained on, so use the same names when predicting with the trained model)
LABEL_COLUMNS = {
    "tags_skill": "skill",
    "tags_knowledge": "knowledge"
}

MAX_SPAN_WIDTH = 12 # GLiNER's default max_width, a span with more tokens than this can not be learned
MAX_TOKENS = 384 # GLiNER's default max_len, a sentence with more tokens than this gets cut off
OUTPUT_FOLDER = Path("gliner_data")


def is_tech(entry):
    return entry["source"] == "tech"

def bio_to_spans(tags: list[str], label: str) -> list:
    """
    Convert BIO tags into GLiNER spans in the format [start, end, label] where both the start and the end are token index (the end token is included)

    example:
    input tag: ["B", "O"]
    Expected output: "[[0, 0, ""knowledge""]]"
    """
    spans = []
    start = None

    # index is the position of the input tage and the tag is the BIO type
    for index, tag in enumerate(tags):

        # B = the beginning of a new span
        if tag.startswith("B"):
            # close the span that was still open (when a B comes straight after another span)
            if start is not None:
                spans.append([start, index - 1, label])

            start = index

        # I = inside a span
        elif tag.startswith("I"):
            # an I with no span open (it has no B before it) so we start the span here
            if start is None:
                start = index

        # O = outside of any span
        else:
            # close the span that was open
            if start is not None:
                spans.append([start, index - 1, label])
                start = None

    # close the span that runs until the last token of the sentence
    if start is not None:
        spans.append([start, len(tags) - 1, label])

    return spans

def convert_entry(entry):
    """
    Convert one SkillSpan entry into the GLiNER training format, returns None (and the reason) if the entry can not be used
    """

    # 1. The sentence is longer than what GLiNER reads so the end of it would be cut off
    if len(entry["tokens"]) > MAX_TOKENS:
        return None, "too_long"

    # 2. Convert the tags of each column into spans and combine them into one list
    spans = []
    for column, label in LABEL_COLUMNS.items():
        spans.extend(bio_to_spans(entry[column], label))

    # 3. Skip the entry if one of its span is too wide (if we only removed that span it will be an unlabelled skill in the sentence)
    for start, end, label in spans:
        if end - start + 1 > MAX_SPAN_WIDTH:
            return None, "span_too_wide"

    # 4. Sort the spans by position so they are easy to read
    spans.sort()

    # 5. The GLiNER training format
    return {"tokenized_text": entry["tokens"], "ner": spans}, None

def convert_split(split):
    """Convert every entry of a split (train, validation or test) and return the GLiNER examples and the number of entries that was skipped"""

    examples = []
    skipped = {"too_long": 0, "span_too_wide": 0}

    for entry in split:
        example, reason = convert_entry(entry)

        if example is None:
            skipped[reason] += 1
            continue

        examples.append(example)

    return examples, skipped


def main():
    dataset = load_dataset("jjzha/skillspan")

    # gets only the infomration where the source is tech
    tech_dataset = dataset.filter(is_tech)

    # Create the folder for the converted data
    OUTPUT_FOLDER.mkdir(exist_ok=True)

    for split_name, split in tech_dataset.items():

        examples, skipped = convert_split(split)

        # Export the examples into a JSON file (train.json, validation.json and test.json)
        with open(OUTPUT_FOLDER / f"{split_name}.json", "w", encoding="utf-8") as file:
            json.dump(examples, file, ensure_ascii=False)

        # count the number of spans of each label to see what we ended up with
        span_counts = {label: 0 for label in LABEL_COLUMNS.values()}
        for example in examples:
            for _, _, label in example["ner"]: # the start and the end are not needed here
                span_counts[label] += 1

        print(f"\n===== {split_name} =====")
        print("Examples saved:", len(examples))
        print("Examples without any span:", sum(1 for example in examples if not example["ner"]))
        print("Spans per label:", span_counts)
        print("Skipped entries:", skipped)


if __name__ == "__main__":
    main()
