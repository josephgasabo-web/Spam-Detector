"""Fine-tunes BERT-Tiny on the SMS spam dataset (spam.csv)."""
import pandas as pd
import torch
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, BertForSequenceClassification

BASE_MODEL = "prajjwal1/bert-tiny"   # general BERT, not yet trained on spam
# bert-tiny uses the same vocabulary as BERT-base (uncased); its own repo has no
# ready-made tokenizer file, so the tokenizer is loaded from BERT-base.
TOKENIZER_MODEL = "google-bert/bert-base-uncased"
OUTPUT_DIR = "my_bert_spam"
EPOCHS = 4
BATCH_SIZE = 16

torch.manual_seed(42)

# 1. Load the data and keep 20% aside for testing
df = pd.read_csv("spam.csv", encoding="latin-1")[["v1", "v2"]]
labels = df["v1"].map({"ham": 0, "spam": 1})
train_x, test_x, train_y, test_y = train_test_split(
    df["v2"].tolist(), labels.tolist(), test_size=0.2,
    random_state=42, stratify=labels)

# 2. Load BERT with a new two-class output layer
tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_MODEL, model_max_length=128)
# bert-tiny's config does not name its model type, so load it as BERT explicitly
model = BertForSequenceClassification.from_pretrained(
    BASE_MODEL, num_labels=2,
    id2label={0: "HAM", 1: "SPAM"}, label2id={"HAM": 0, "SPAM": 1})


def encode(texts):
    return tokenizer(texts, padding=True, truncation=True,
                     max_length=128, return_tensors="pt")


# 3. Train (this is the fine-tuning)
loader = DataLoader(list(zip(train_x, train_y)), batch_size=BATCH_SIZE, shuffle=True)
optimizer = torch.optim.AdamW(model.parameters(), lr=5e-5)
model.train()
for epoch in range(EPOCHS):
    total = 0.0
    for texts, y in loader:
        optimizer.zero_grad()
        loss = model(**encode(list(texts)), labels=y).loss
        loss.backward()
        optimizer.step()
        total += loss.item()
    print(f"Epoch {epoch + 1}/{EPOCHS}  average loss: {total / len(loader):.4f}")

# 4. Test on messages the model never saw
model.eval()
predictions = []
with torch.no_grad():
    for i in range(0, len(test_x), BATCH_SIZE):
        logits = model(**encode(test_x[i:i + BATCH_SIZE])).logits
        predictions += logits.argmax(dim=1).tolist()
print(classification_report(test_y, predictions, target_names=["ham", "spam"], digits=3))

# 5. Save your model
model.save_pretrained(OUTPUT_DIR)
tokenizer.save_pretrained(OUTPUT_DIR)
print(f"Saved to {OUTPUT_DIR}/")
