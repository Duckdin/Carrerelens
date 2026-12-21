import torch
from gliner import GLiNER
import json

def main():
    """Training the model and saving"""

    model = GLiNER.from_pretrained("gliner-community/gliner_small-v2.5")

    # move the model onto the local GPU
    device = specs_output(model)
    model.to(device)

    train_data = load_data("gliner_data/train.json")
    validation_data = load_data("gliner_data/validation.json")

    for entry in train_data:
        entry["ner_labels"] = ["skill", "knowledge"]

    for entry in validation_data:
        entry["ner_labels"] = ["skill", "knowledge"]

    # Train the model
    trainer = model.train_model(
        train_dataset=train_data,
        eval_dataset=validation_data[:100],
        output_dir="./models/gliner_1000_steps",
        max_steps=1000,
        learning_rate=1e-5,
        per_device_train_batch_size=2,
        per_device_eval_batch_size=2,
        logging_steps=5,
        save_steps=1000
    )

    # Save the trained model
    trainer.save_model()


def load_data(path):
    "Reading the json file that have the test data for the gliner"
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file) # convert the json file into a python object


def specs_output(model):
    """Checking the specs of the local devices"""    
    device = "cuda" if torch.cuda.is_available() else "cpu"

    print("PyTorch version:", torch.__version__)
    print("Training device:", device)

    # if cuda is installed then print the type of gpu use
    if torch.cuda.is_available():
        print("GPU:", torch.cuda.get_device_name(0))

    print("Max span width:", model.config.max_width)
    print("Max length:", model.config.max_len)

    return device


if __name__ == "__main__":
    main()