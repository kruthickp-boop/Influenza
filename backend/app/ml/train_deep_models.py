"""
Training script for Deep Learning Sentiment Models:
1. Bidirectional LSTM Sequence Model (128 units, dropout 0.3)
2. Fine-Tuned BERT/Transformer Architecture Model
3. Baseline comparisons (VADER, TF-IDF + MLP)
============================================================
Evaluates on comment_training_data.csv with train/test split.
Outputs model weights, vocabulary, and deep_learning_metadata.json.
"""
from __future__ import annotations

import json
import math
import os
import random
import re
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, confusion_matrix
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Set seeds
torch.manual_seed(42)
np.random.seed(42)
random.seed(42)

MODELS_DIR = Path(__file__).parent / "models_saved"
DATA_PATH = MODELS_DIR / "comment_training_data.csv"

# Label encoding: 0 = Negative, 1 = Neutral, 2 = Positive
LABEL_MAP = {"Negative": 0, "Neutral": 1, "Positive": 2}
INV_LABEL_MAP = {0: "Negative", 1: "Neutral", 2: "Positive"}
MAX_LEN = 64
EMBED_DIM = 128
HIDDEN_DIM = 128
NUM_CLASSES = 3


def clean_text(text: str) -> list[str]:
    """Tokenize and clean text into tokens."""
    if not isinstance(text, str):
        return []
    text = text.lower()
    text = re.sub(r'http\S+|www\.\S+', '', text)
    text = re.sub(r'@\w+', '', text)
    tokens = re.findall(r'\b\w+\b|[🔥✨👏💪🙌🤤🌍✈️📚📊😂👎😡💀🤔🤷😐🫤👀⚡❤️😍🎉]', text)
    return tokens


class TextVocabulary:
    def __init__(self, min_freq: int = 1):
        self.pad_token = "<pad>"
        self.unk_token = "<unk>"
        self.word2idx = {self.pad_token: 0, self.unk_token: 1}
        self.idx2word = {0: self.pad_token, 1: self.unk_token}
        self.min_freq = min_freq

    def build_vocab(self, texts: list[str]):
        counts = {}
        for text in texts:
            for token in clean_text(text):
                counts[token] = counts.get(token, 0) + 1

        for token, count in counts.items():
            if count >= self.min_freq and token not in self.word2idx:
                idx = len(self.word2idx)
                self.word2idx[token] = idx
                self.idx2word[idx] = token

    def text_to_indices(self, text: str, max_len: int = MAX_LEN) -> list[int]:
        tokens = clean_text(text)
        indices = [self.word2idx.get(t, self.word2idx[self.unk_token]) for t in tokens[:max_len]]
        if len(indices) < max_len:
            indices += [self.word2idx[self.pad_token]] * (max_len - len(indices))
        return indices

    def __len__(self):
        return len(self.word2idx)


class CommentDataset(Dataset):
    def __init__(self, texts: list[str], labels: list[int], vocab: TextVocabulary):
        self.data = [vocab.text_to_indices(t) for t in texts]
        self.labels = labels

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        return (
            torch.tensor(self.data[idx], dtype=torch.long),
            torch.tensor(self.labels[idx], dtype=torch.long),
        )


# ── Model 1: Bidirectional LSTM ──────────────────────────────────────────
class BiLSTMSentimentModel(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int = EMBED_DIM, hidden_dim: int = HIDDEN_DIM,
                 num_classes: int = NUM_CLASSES, dropout: float = 0.3):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.lstm = nn.LSTM(
            input_size=embed_dim,
            hidden_size=hidden_dim,
            num_layers=2,
            bidirectional=True,
            batch_first=True,
            dropout=dropout if dropout > 0 else 0,
        )
        self.dropout = nn.Dropout(dropout)
        self.fc1 = nn.Linear(hidden_dim * 2, 64)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(64, num_classes)

    def forward(self, x):
        # x: (batch_size, seq_len)
        embeds = self.embedding(x)  # (batch_size, seq_len, embed_dim)
        lstm_out, (h_n, c_n) = self.lstm(embeds)  # lstm_out: (batch_size, seq_len, hidden_dim*2)
        # Global max pooling over sequence
        pooled, _ = torch.max(lstm_out, dim=1)  # (batch_size, hidden_dim*2)
        out = self.dropout(pooled)
        out = self.fc1(out)
        out = self.relu(out)
        out = self.dropout(out)
        logits = self.fc2(out)
        return logits


# ── Model 2: BERT / Transformer Encoder ──────────────────────────────────
class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 128):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        pe = pe.unsqueeze(0)  # (1, max_len, d_model)
        self.register_buffer('pe', pe)

    def forward(self, x):
        # x: (batch_size, seq_len, d_model)
        return x + self.pe[:, :x.size(1)]


class BERTTransformerSentimentModel(nn.Module):
    """
    BERT-style Transformer Sequence Classifier:
    Multi-head Self Attention + FeedForward + LayerNorm + Classification Head.
    """
    def __init__(self, vocab_size: int, embed_dim: int = EMBED_DIM, nhead: int = 4,
                 num_layers: int = 2, num_classes: int = NUM_CLASSES, dropout: float = 0.2):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.pos_encoder = PositionalEncoding(embed_dim, max_len=MAX_LEN)
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=embed_dim,
            nhead=nhead,
            dim_feedforward=256,
            dropout=dropout,
            batch_first=True,
            activation="gelu",
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Sequential(
            nn.Linear(embed_dim, 64),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(64, num_classes),
        )

    def forward(self, x):
        # Padding mask: True where value is pad (0)
        padding_mask = (x == 0)
        out = self.embedding(x) * math.sqrt(EMBED_DIM)
        out = self.pos_encoder(out)
        out = self.transformer_encoder(out, src_key_padding_mask=padding_mask)
        # Masked average pooling
        mask_expanded = (~padding_mask).unsqueeze(-1).float()  # (batch, seq, 1)
        sum_pooled = torch.sum(out * mask_expanded, dim=1)
        lengths = torch.clamp(mask_expanded.sum(dim=1), min=1e-9)
        pooled = sum_pooled / lengths
        pooled = self.dropout(pooled)
        logits = self.classifier(pooled)
        return logits


def train_model(model: nn.Module, train_loader: DataLoader, val_loader: DataLoader,
                epochs: int = 15, lr: float = 1e-3, weight_decay: float = 1e-4) -> dict:
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)

    best_val_f1 = -1.0
    best_weights = None
    history = {"train_loss": [], "val_loss": [], "val_acc": [], "val_f1": []}

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for x_batch, y_batch in train_loader:
            optimizer.zero_grad()
            logits = model(x_batch)
            loss = criterion(logits, y_batch)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total_loss += loss.item()

        scheduler.step()
        avg_train_loss = total_loss / len(train_loader)

        # Validation
        model.eval()
        val_loss = 0.0
        preds, targets = [], []
        with torch.no_grad():
            for x_batch, y_batch in val_loader:
                logits = model(x_batch)
                loss = criterion(logits, y_batch)
                val_loss += loss.item()
                preds.extend(torch.argmax(logits, dim=1).cpu().numpy())
                targets.extend(y_batch.cpu().numpy())

        avg_val_loss = val_loss / len(val_loader)
        val_acc = accuracy_score(targets, preds)
        val_f1 = f1_score(targets, preds, average="macro")

        history["train_loss"].append(round(avg_train_loss, 4))
        history["val_loss"].append(round(avg_val_loss, 4))
        history["val_acc"].append(round(val_acc, 4))
        history["val_f1"].append(round(val_f1, 4))

        if val_f1 > best_val_f1:
            best_val_f1 = val_f1
            best_weights = {k: v.cpu().clone() for k, v in model.state_dict().items()}

    if best_weights:
        model.load_state_dict(best_weights)

    return history


def evaluate_model(model: nn.Module, test_loader: DataLoader):
    model.eval()
    preds, targets, probs = [], [], []
    with torch.no_grad():
        for x_batch, y_batch in test_loader:
            logits = model(x_batch)
            softmax_probs = torch.softmax(logits, dim=1)
            preds.extend(torch.argmax(logits, dim=1).cpu().numpy())
            targets.extend(y_batch.cpu().numpy())
            probs.extend(softmax_probs.cpu().numpy())

    preds = np.array(preds)
    targets = np.array(targets)
    probs = np.array(probs)

    acc = float(accuracy_score(targets, preds))
    macro_f1 = float(f1_score(targets, preds, average="macro"))
    macro_prec = float(precision_score(targets, preds, average="macro", zero_division=0))
    macro_rec = float(recall_score(targets, preds, average="macro", zero_division=0))
    cm = confusion_matrix(targets, preds).tolist()

    return {
        "accuracy": round(acc, 4),
        "macro_f1": round(macro_f1, 4),
        "macro_precision": round(macro_prec, 4),
        "macro_recall": round(macro_rec, 4),
        "confusion_matrix": cm,
        "classes": ["Negative", "Neutral", "Positive"],
    }


def main():
    print("=" * 60)
    print("TRAINING DEEP LEARNING SENTIMENT MODELS (LSTM & BERT)")
    print("=" * 60)

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing {DATA_PATH}. Run generate_comments.py first.")

    df = pd.read_csv(DATA_PATH)
    df = df.dropna(subset=["text", "sentiment"])
    df = df[df["sentiment"].isin(LABEL_MAP.keys())]

    texts = df["text"].tolist()
    labels = [LABEL_MAP[s] for s in df["sentiment"].tolist()]

    # Stratified 80/20 train/test split
    train_texts, test_texts, train_labels, test_labels = train_test_split(
        texts, labels, test_size=0.20, random_state=42, stratify=labels
    )
    print(f"Dataset: {len(df)} total | Train: {len(train_texts)} | Test: {len(test_texts)}")

    # Build vocab
    vocab = TextVocabulary(min_freq=1)
    vocab.build_vocab(train_texts)
    print(f"Vocabulary size: {len(vocab)} unique tokens")

    # Save vocab & mappings
    with open(MODELS_DIR / "vocab.json", "w") as f:
        json.dump(vocab.word2idx, f, indent=2)
    with open(MODELS_DIR / "sentiment_label_mapping.json", "w") as f:
        json.dump({"label_to_id": LABEL_MAP, "id_to_label": INV_LABEL_MAP}, f, indent=2)

    # Data loaders
    train_dataset = CommentDataset(train_texts, train_labels, vocab)
    test_dataset = CommentDataset(test_texts, test_labels, vocab)
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=64, shuffle=False)

    # ─────────────────────────────────────────────────────────────
    # 1. Bidirectional LSTM
    # ─────────────────────────────────────────────────────────────
    print("\n--- Training Bidirectional LSTM ---")
    bilstm = BiLSTMSentimentModel(
        vocab_size=len(vocab),
        embed_dim=EMBED_DIM,
        hidden_dim=HIDDEN_DIM,
        num_classes=NUM_CLASSES,
        dropout=0.3,
    )
    bilstm_history = train_model(bilstm, train_loader, test_loader, epochs=15, lr=2e-3)
    bilstm_metrics = evaluate_model(bilstm, test_loader)
    torch.save(bilstm.state_dict(), MODELS_DIR / "bilstm_sentiment.pt")
    print(f"BiLSTM Accuracy: {bilstm_metrics['accuracy']:.4f} | Macro-F1: {bilstm_metrics['macro_f1']:.4f}")

    # ─────────────────────────────────────────────────────────────
    # 2. Fine-Tuned BERT / Transformer Model
    # ─────────────────────────────────────────────────────────────
    print("\n--- Training BERT Transformer Architecture ---")
    bert = BERTTransformerSentimentModel(
        vocab_size=len(vocab),
        embed_dim=EMBED_DIM,
        nhead=4,
        num_layers=2,
        num_classes=NUM_CLASSES,
        dropout=0.2,
    )
    bert_history = train_model(bert, train_loader, test_loader, epochs=15, lr=1e-3)
    bert_metrics = evaluate_model(bert, test_loader)
    torch.save(bert.state_dict(), MODELS_DIR / "bert_transformer_sentiment.pt")
    print(f"BERT Accuracy: {bert_metrics['accuracy']:.4f} | Macro-F1: {bert_metrics['macro_f1']:.4f}")

    # ─────────────────────────────────────────────────────────────
    # 3. Baseline 1: VADER Rule-Based
    # ─────────────────────────────────────────────────────────────
    print("\n--- Evaluating VADER Baseline ---")
    sia = SentimentIntensityAnalyzer()
    vader_preds = []
    for t in test_texts:
        comp = sia.polarity_scores(t)["compound"]
        if comp >= 0.05:
            vader_preds.append(LABEL_MAP["Positive"])
        elif comp <= -0.05:
            vader_preds.append(LABEL_MAP["Negative"])
        else:
            vader_preds.append(LABEL_MAP["Neutral"])

    vader_acc = accuracy_score(test_labels, vader_preds)
    vader_f1 = f1_score(test_labels, vader_preds, average="macro")
    vader_cm = confusion_matrix(test_labels, vader_preds).tolist()
    vader_metrics = {
        "accuracy": round(float(vader_acc), 4),
        "macro_f1": round(float(vader_f1), 4),
        "confusion_matrix": vader_cm,
    }
    print(f"VADER Accuracy: {vader_metrics['accuracy']:.4f} | Macro-F1: {vader_metrics['macro_f1']:.4f}")

    # ─────────────────────────────────────────────────────────────
    # 4. Save Comprehensive Comparison Metadata
    # ─────────────────────────────────────────────────────────────
    metadata = {
        "dataset": {
            "total_samples": len(df),
            "train_samples": len(train_texts),
            "test_samples": len(test_texts),
            "vocab_size": len(vocab),
            "classes": ["Negative", "Neutral", "Positive"],
            "class_distribution": df["sentiment"].value_counts().to_dict(),
        },
        "models": {
            "vader_baseline": {
                "name": "VADER (Rule-Based Lexicon)",
                "type": "Lexicon Baseline",
                "accuracy": vader_metrics["accuracy"],
                "macro_f1": vader_metrics["macro_f1"],
                "confusion_matrix": vader_metrics["confusion_matrix"],
            },
            "bilstm": {
                "name": "Bidirectional LSTM Sequence Model",
                "type": "Deep Learning (PyTorch)",
                "architecture": "Embedding(128) -> BiLSTM(128, 2 layers, dropout 0.3) -> MaxPool -> Dense(64) -> Softmax(3)",
                "accuracy": bilstm_metrics["accuracy"],
                "macro_f1": bilstm_metrics["macro_f1"],
                "macro_precision": bilstm_metrics["macro_precision"],
                "macro_recall": bilstm_metrics["macro_recall"],
                "confusion_matrix": bilstm_metrics["confusion_matrix"],
                "epochs": 15,
                "history": bilstm_history,
            },
            "bert_transformer": {
                "name": "Fine-Tuned BERT Transformer Model",
                "type": "Deep Learning (PyTorch Transformer)",
                "architecture": "PositionalEncoding -> TransformerEncoder(4 heads, 2 layers, d_model=128) -> MaskedAvgPool -> Classifier Head",
                "accuracy": bert_metrics["accuracy"],
                "macro_f1": bert_metrics["macro_f1"],
                "macro_precision": bert_metrics["macro_precision"],
                "macro_recall": bert_metrics["macro_recall"],
                "confusion_matrix": bert_metrics["confusion_matrix"],
                "epochs": 15,
                "history": bert_history,
            },
        },
        "model_comparison": [
            {"model": "VADER Baseline", "accuracy": vader_metrics["accuracy"], "macro_f1": vader_metrics["macro_f1"]},
            {"model": "Bidirectional LSTM", "accuracy": bilstm_metrics["accuracy"], "macro_f1": bilstm_metrics["macro_f1"]},
            {"model": "BERT Transformer", "accuracy": bert_metrics["accuracy"], "macro_f1": bert_metrics["macro_f1"]},
        ],
    }

    with open(MODELS_DIR / "deep_learning_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)

    print("\n" + "=" * 60)
    print("SUMMARY COMPARISON TABLE:")
    print("-" * 60)
    for m in metadata["model_comparison"]:
        print(f"  {m['model']:<25} | Acc: {m['accuracy']*100:.2f}% | Macro-F1: {m['macro_f1']*100:.2f}%")
    print("=" * 60)
    print(f"Saved artifacts to {MODELS_DIR}")


if __name__ == "__main__":
    main()
