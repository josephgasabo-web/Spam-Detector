# 📧 Spam & AI-Phishing Detector

A Python command-line tool that classifies messages as spam or legitimate with a transformer model, scans for the polished phrasing typical of AI-written phishing, checks email headers for spoofing, and explains which words triggered each verdict.

## ✨ Features

- **Transformer model.** BERT-Tiny fine-tuned on the SMS Spam dataset (about 98% validation accuracy, 17 MB)
- **Offline fallback.** If the transformer can't load, a TF-IDF + Logistic Regression model trains on the Kaggle dataset instead
- **AI-phishing pattern scan.** Five categories: urgency, impersonation, suspicious requests (including gift cards and QR codes), reward lures, and AI-style formal phrasing
- **Safety net.** When the model says "OK" but 3+ phishing patterns appear, the message is marked **Suspicious** instead of passing silently
- **Email header analysis.** SPF, DKIM and DMARC results, Reply-To domain mismatches, and risky domains such as `.xyz` or `.zip`
- **Explainability.** Lists the exact trigger words, matched as whole words, so "window" never counts as "win"
## ⚡ Try it in 2 minutes

**In your browser (no install):** click the green **Code** button → **Codespaces** → **Create codespace on main**. When the terminal opens, run:

```bash
pip install transformers torch pandas scikit-learn
python spam_detector.py
```

**On your computer (Python 3.8+):**

```bash
git clone https://github.com/josephgasabo-web/spam-detector.git
cd spam-detector
pip install transformers torch pandas scikit-learn
python spam_detector.py
```

The first run downloads a small 17 MB model and then analyzes 5 sample messages automatically.

**Things to try:**
- Paste a phishing-style message:
  `Kindly be advised that your account has been suspended. Verify your identity immediately.`
- Paste a normal one: `Can you send me the notes from class?`
- Type `header`, paste the lines below, then press Enter on an empty line:
  ```
  From: PayPal <support@paypal.com>
  Reply-To: help@paypal-secure.xyz
  Authentication-Results: spf=fail dkim=pass dmarc=fail
  ```
- Type `quit` to exit

> On a Mac, use `python3` and `pip3` instead of `python` and `pip`.
## 🧠 How It Works

```
Message or email headers
        │
        ├─ 1. Transformer model (or offline fallback)  → spam / legitimate + confidence
        ├─ 2. Phishing pattern scan                    → matched phrases by category
        ├─ 3. Header analysis                          → SPF / DKIM / DMARC / domain flags
        └─ 4. Trigger words                            → why it was flagged
        │
   Final verdict: ✅ LEGITIMATE · ⚠️ SUSPICIOUS · 🚨 SPAM / PHISHING
```

### Why scan for AI-written phishing?

Phishing used to be easy to spot by its spelling mistakes. Now that anyone can generate fluent, professional text, scammers write cleaner messages, often with stiff, overly formal phrasing like "Kindly be advised" or "Your prompt action is required." Combining a trained model with explicit patterns catches messages that slip past either one alone.

## 🚀 Setup

```bash
git clone https://github.com/josephgasabo-web/spam-detector.git
cd spam-detector
pip install transformers torch pandas scikit-learn
python spam_detector.py
```

The first run downloads the transformer model automatically.

**Offline option:** download `spam.csv` from the [SMS Spam Collection on Kaggle](https://www.kaggle.com/datasets/uciml/sms-spam-collection-dataset) and put it in the project folder. Without `transformers`/`torch` or an internet connection, the tool trains and uses the fallback model instead.

## 💻 Example Output

```
============================================================
  Message    : "Kindly be advised that your account has been suspended. Veri..."
  Verdict    : 🚨 SPAM / PHISHING
  Model conf.: 97.4%
  🤖 HIGH phishing-pattern risk
------------------------------------------------------------
  🔍 Trigger words: verify, suspended, immediately
------------------------------------------------------------
  🤖 Phishing pattern analysis:
    ⚠️  Urgency language: immediately
    ⚠️  Impersonation attempt: your account has been suspended, verify your identity
    ⚠️  AI-style formal phrasing: kindly be advised
============================================================
```

Type `header` to paste email headers:

```
  📨 Header analysis:
  From     : PayPal <support@paypal.com>
  Reply-To : help@paypal-secure.xyz
  🚨 Reply-To goes to a different domain than From (a common phishing trick)
  🚨 SPF failed: the sender may be spoofed
  ✅ DKIM passed
  🚨 Suspicious domain: paypal-secure.xyz
```

## ⚠️ Limitations

The transformer was trained on SMS messages, so long emails may score less reliably than texts. The pattern scan and header checks help cover that gap. This is a learning project, not a replacement for your email provider's filters.

## 📦 Technologies

| Tool | Purpose |
|---|---|
| Hugging Face Transformers + PyTorch | BERT-Tiny spam classifier |
| scikit-learn + pandas | Offline fallback model |
| `re` (built-in) | Phishing patterns, header parsing, explainability |

## Training my own model
I fine-tuned [prajjwal1/bert-tiny](https://huggingface.co/prajjwal1/bert-tiny) on the
SMS Spam Collection dataset (5,572 messages, 80/20 train/test split) with `train_bert.py`.

Results on 1,115 held-out messages: accuracy 99.2%, spam precision 97.9%, spam recall 96.0%.

To retrain: download `spam.csv` from Kaggle into this folder, then run
`python train_bert.py`. The detector uses `my_bert_spam/` automatically.

## 👤 Author

**Joseph Coclet Gasabo**
Cybersecurity & AI Student, Central Piedmont Community College, Charlotte, NC
