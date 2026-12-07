"""
Generate synthetic audience comments for ML training.
============================================================
The provided Kaggle CSVs contain engagement COUNTS but no actual
audience comment text.  To train text-based models (LSTM, BERT)
we generate realistic synthetic comments mapped to the existing
Category × Sentiment labels from social_media_engagement_dataset.csv
and the 100 real captions from instagram_reach.csv.

This is explicitly documented as synthetic training data.
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

import pandas as pd
import numpy as np

PROJECT_ROOT = Path(__file__).parent.parent.parent.parent  # ml -> app -> backend -> Influenza
DATA_DIR = PROJECT_ROOT
OUTPUT_PATH = Path(__file__).parent / "models_saved" / "comment_training_data.csv"

# ── Template pools per (category, sentiment) ───────────────────────────
# Each list contains many varied comment templates.
# {topic} gets replaced with a random topic noun for variety.

TEMPLATES = {
    # ── POSITIVE ─────────────────────────────────────────────
    ("Technology", "Positive"): [
        "This tech review is amazing! Very helpful 🔥",
        "Great content, learned so much about this gadget",
        "Best tech channel ever, keep it up!",
        "Love how you explained the features, subscribed!",
        "This is exactly the review I was looking for 👏",
        "Your production quality is incredible, well done!",
        "Finally someone who gives honest tech reviews!",
        "I bought this after your review, totally worth it",
        "You make tech so easy to understand, thank you!",
        "Brilliant breakdown of the specs, really useful",
    ],
    ("Health", "Positive"): [
        "This workout changed my life, thank you so much!",
        "Best fitness tips I've found online 💪",
        "Your meal prep ideas are amazing and easy to follow",
        "I've lost 10 pounds following your advice!",
        "Love the positive energy in your videos!",
        "Such motivating content, exactly what I needed today",
        "Your wellness tips are backed by real science, respect!",
        "Great form demonstration, very clear instructions",
        "This routine is perfect for beginners like me",
        "You inspire me to keep going every day 🙌",
    ],
    ("Lifestyle", "Positive"): [
        "Your aesthetic is absolutely goals! Love every post",
        "Such beautiful content, always brightens my feed ✨",
        "Love how authentic and real you are with your audience",
        "These outfit ideas are stunning, adding to my wishlist!",
        "Your home decor inspo is everything I needed",
        "Living vicariously through your amazing content!",
        "You have such great taste, never disappointing",
        "I tried your recommendation and absolutely loved it!",
        "Your positivity is contagious, keep shining!",
        "Best lifestyle content on the platform hands down",
    ],
    ("Entertainment", "Positive"): [
        "I can't stop laughing, this is comedy gold 😂",
        "Your content always makes my day so much better!",
        "This is the funniest thing I've seen all week",
        "You deserve way more followers, so entertaining!",
        "Had to share this with all my friends immediately",
        "Your creativity is on another level!",
        "Every video is better than the last, love it!",
        "This brightened my entire day, thank you!",
        "Pure talent and entertainment, well done!",
        "You're genuinely one of my favorite creators 🌟",
    ],
    ("Food", "Positive"): [
        "Made this recipe last night, it was delicious! 🤤",
        "Your cooking videos are so relaxing and helpful",
        "Best food content on the platform, seriously!",
        "I've tried 10 of your recipes, all amazing!",
        "The presentation is beautiful and taste is incredible",
        "Your meal ideas have transformed my weekly cooking",
        "This looks so good I had to screenshot the recipe",
        "Restaurant quality at home, thank you for sharing!",
        "My family loved this dish, making it again tonight!",
        "Your step by step instructions are so easy to follow",
    ],
    ("Travel", "Positive"): [
        "Adding this to my bucket list immediately! 🌍",
        "Your travel vlogs are the best escape from daily life",
        "This destination looks absolutely breathtaking!",
        "Thanks for the travel tips, so helpful for planning!",
        "Living vicariously through your adventures!",
        "Your photography of this place is stunning!",
        "I visited this place because of you, amazing experience!",
        "Can't wait to see more from this trip!",
        "Best travel recommendations I've ever followed",
        "You capture the beauty of every place so well ✈️",
    ],
    ("Education", "Positive"): [
        "Learned more in this video than my entire semester!",
        "Thank you for making this topic so easy to understand",
        "Your explanations are clear and concise, great job!",
        "This helped me pass my exam, genuinely grateful!",
        "Educational content done right, subscribed!",
        "I love how you break down complex concepts so simply",
        "This is the kind of content the internet needs more of",
        "Please keep making videos, they are incredibly helpful!",
        "You should be a professor, amazing teaching skills!",
        "Best educational content creator out there 📚",
    ],
    ("Business", "Positive"): [
        "Great business insights, very actionable advice!",
        "Your tips helped me grow my startup significantly",
        "Finally someone giving real business advice, not hype",
        "Excellent analysis of the market trends!",
        "Implemented your strategy and saw results in a week!",
        "This kind of value-packed content is rare, thank you!",
        "Your financial tips are genuinely helpful!",
        "Best business content I've come across online",
        "These productivity tips changed my workflow completely",
        "Love how data-driven your recommendations are 📊",
    ],

    # ── NEGATIVE ─────────────────────────────────────────────
    ("Technology", "Negative"): [
        "This review is completely biased and misleading",
        "You clearly got paid to say good things about this",
        "Terrible product, wasted my money after this review",
        "Your tech knowledge is questionable at best",
        "So many errors in this review, do better research",
        "Clickbait title, the actual content is disappointing",
        "You didn't even mention the major issues with this",
        "This product broke after a week, thanks for nothing",
        "Stop promoting garbage products to your followers",
        "Unsubscribing, the quality has really gone downhill",
    ],
    ("Health", "Negative"): [
        "This advice could seriously hurt someone, be careful!",
        "You're not qualified to give medical advice like this",
        "Tried this workout and injured my back, terrible form",
        "This diet advice is dangerous and not science-based",
        "Stop spreading health misinformation please",
        "This routine is way too intense for beginners",
        "Your supplement recommendations are questionable",
        "I followed this and gained weight instead, disappointed",
        "Please consult actual doctors before posting this",
        "This is irresponsible content that could harm people",
    ],
    ("Lifestyle", "Negative"): [
        "This is so fake and inauthentic, nobody lives like this",
        "All you do is promote products, where's the real content?",
        "Your lifestyle is completely unrealistic and harmful",
        "Another sponsored post pretending to be genuine, boring",
        "You're promoting unrealistic beauty standards",
        "So materialistic and shallow, unfollowing",
        "This comes across as very out of touch with reality",
        "All style and no substance in any of your content",
        "You clearly just do this for the free products",
        "Stop pretending your life is perfect, it's exhausting",
    ],
    ("Entertainment", "Negative"): [
        "This isn't funny at all, just cringeworthy",
        "Your content quality has really dropped lately",
        "Tried too hard to be funny and completely missed",
        "Recycling the same jokes over and over, boring",
        "This is offensive and not entertaining in the slightest",
        "I can't believe people actually find this entertaining",
        "The audio quality is terrible, can't even hear properly",
        "Your editing is so bad it ruins the whole video",
        "Unfunny and annoying, wasting everyone's time",
        "Please stop, this type of content is embarrassing",
    ],
    ("Food", "Negative"): [
        "Tried this recipe and it tasted absolutely terrible",
        "Your cooking technique is completely wrong here",
        "This is not how you make this dish, so disrespectful",
        "The ingredients list is wrong, this doesn't work",
        "Such a waste of good ingredients following your recipe",
        "You clearly don't know what you're doing in the kitchen",
        "This looks nothing like the final result you showed",
        "Food safety issues in this video, very concerning",
        "Overly complicated for a mediocre result, not worth it",
        "My family hated this dish, very disappointing recipe",
    ],
    ("Travel", "Negative"): [
        "This place was nothing like you showed, very misleading",
        "You only show the good parts and hide the problems",
        "Your travel advice is dangerous and irresponsible",
        "This destination was overpriced and overcrowded",
        "Stop promoting overtourism to these fragile places",
        "Your recommendations were terrible, wasted my trip",
        "Heavy filters making everything look better than reality",
        "You clearly didn't actually stay there, just took photos",
        "This travel advice is outdated and inaccurate",
        "Very disappointing experience following your guide",
    ],
    ("Education", "Negative"): [
        "This explanation is completely wrong, please fact check",
        "You're spreading misinformation with this content",
        "As a teacher, this makes me cringe at the errors",
        "Your understanding of this topic is very superficial",
        "This oversimplification is actually harmful to learning",
        "So many factual errors in this video, embarrassing",
        "You need to cite your sources, this is not credible",
        "This is misleading and will confuse students",
        "Very disappointed in the accuracy of this content",
        "Please stop teaching things you don't understand",
    ],
    ("Business", "Negative"): [
        "This is terrible financial advice that will lose people money",
        "You have no real business experience, just theory",
        "Stop selling dreams and get real about entrepreneurship",
        "Your tips are generic and unhelpful, heard them all before",
        "This is just a pyramid scheme pitch disguised as advice",
        "Very irresponsible to promote this investment strategy",
        "Your success numbers are clearly fabricated",
        "Following your advice was a costly mistake for me",
        "All talk and no real actionable strategies",
        "This is just regurgitated content from other creators",
    ],

    # ── NEUTRAL ──────────────────────────────────────────────
    ("Technology", "Neutral"): [
        "Interesting review, I'll think about it before buying",
        "Can you compare this with the previous model?",
        "What's the battery life like in real daily usage?",
        "Does this work with other accessories?",
        "I saw a similar review with different conclusions",
        "The specs seem decent for the price point",
        "Would be nice to see a follow-up after long-term use",
        "How does this perform in cold weather conditions?",
        "Seems like a good product but not sure if it's for me",
        "Thanks for the review, still deciding between options",
    ],
    ("Health", "Neutral"): [
        "How many days a week should I do this routine?",
        "What's the recommended rest time between sets?",
        "Can this be modified for people with knee problems?",
        "I've been doing something similar, decent results",
        "What qualifications do you have in this area?",
        "Interesting approach, different from what my trainer says",
        "Would this work for someone over 50?",
        "What equipment do I need for this at home?",
        "Seems okay but I'd want more research backing it up",
        "How long before you typically see results?",
    ],
    ("Lifestyle", "Neutral"): [
        "Where did you get that item? Looks interesting",
        "How much does this cost approximately?",
        "Is this available in other colors?",
        "Nice content, been following for a while now",
        "Can you do a room tour sometime?",
        "What camera do you use for your photos?",
        "I have a similar setup but in a different style",
        "Interesting aesthetic choice, quite unique",
        "How long did it take to set this up?",
        "Would like to see more details on your daily routine",
    ],
    ("Entertainment", "Neutral"): [
        "This was okay, not your best but not bad either",
        "I didn't get the reference in the middle part",
        "How long did this take to film?",
        "Interesting concept, curious where you'll take it next",
        "My friend recommended this channel to me",
        "The production quality is decent for the content",
        "Not really my type of humor but I can see the appeal",
        "First time watching, will check out more videos",
        "Some parts were good, others felt a bit slow",
        "What software do you use for editing?",
    ],
    ("Food", "Neutral"): [
        "Can I substitute the butter with olive oil?",
        "How many servings does this recipe make?",
        "What temperature should the oven be set to?",
        "Can this be made ahead and frozen?",
        "Interesting recipe, might try it this weekend",
        "How long does it keep in the refrigerator?",
        "Is there a vegan version of this recipe?",
        "The plating looks nice, what plate is that?",
        "Can I use a different type of flour for this?",
        "Not sure about the seasoning choices but interesting",
    ],
    ("Travel", "Neutral"): [
        "What time of year did you visit this place?",
        "How much did the entire trip cost approximately?",
        "Is it safe for solo female travelers?",
        "How many days would you recommend staying there?",
        "Did you need a visa for this destination?",
        "What hotel or accommodation did you stay at?",
        "How's the local food scene in this area?",
        "Is English widely spoken there?",
        "I've been there too, decent place to visit",
        "Considering this for my next trip, thanks for the info",
    ],
    ("Education", "Neutral"): [
        "Can you explain the part at around 3:45 again?",
        "What textbook do you recommend for further reading?",
        "Is this concept tested in the AP exam?",
        "I have a different understanding of this topic",
        "Could you do a follow-up on the advanced version?",
        "How does this relate to what we learned before?",
        "Thanks for the video, will need to rewatch to fully grasp",
        "What prerequisites should I know before this topic?",
        "Your approach is different from my professor's method",
        "When is the next video in this series coming out?",
    ],
    ("Business", "Neutral"): [
        "What industry does this strategy work best for?",
        "How much initial investment is needed for this?",
        "Can you share some case studies or examples?",
        "This seems similar to what another creator suggested",
        "What's the typical timeline for seeing ROI?",
        "Interesting perspective, but every market is different",
        "Does this apply to service-based businesses too?",
        "I've tried something similar with mixed results",
        "Would be great to hear from people who've done this",
        "What tools or software do you recommend for this?",
    ],
}


def generate_comments(n_per_combo: int = 50, seed: int = 42) -> pd.DataFrame:
    """Generate synthetic audience comments from template pools."""
    random.seed(seed)
    np.random.seed(seed)

    rows = []
    for (category, sentiment), templates in TEMPLATES.items():
        for i in range(n_per_combo):
            # Pick a random template (with replacement) + slight variation
            text = random.choice(templates)

            # Occasionally add emoji or emphasis variation
            if random.random() < 0.3:
                emojis = ["👍", "🙌", "😊", "💯", "🔥", "❤️", "👏", "💪", "😍", "🎉",
                          "😂", "👎", "😡", "💀", "🤔", "🤷", "😐", "🫤", "👀", "⚡"]
                text += " " + random.choice(emojis)

            if random.random() < 0.15:
                # Add a slight variation
                prefixes = ["Honestly, ", "IMO ", "Tbh ", "Ngl ", "fr fr ", ""]
                text = random.choice(prefixes) + text

            rows.append({
                "text": text,
                "sentiment": sentiment,
                "category": category,
                "source": "synthetic",
            })

    df = pd.DataFrame(rows)
    return df


def build_training_dataset() -> pd.DataFrame:
    """
    Combine:
    1. Real captions from instagram_reach.csv (100 rows)
    2. Synthetic audience comments (~1200 rows from templates)
    """
    from nltk.sentiment.vader import SentimentIntensityAnalyzer

    parts = []

    # Part 1: Real captions from instagram_reach.csv
    reach_path = DATA_DIR / "instagram_reach.csv"
    if reach_path.exists():
        df_reach = pd.read_csv(reach_path)
        df_reach = df_reach.dropna(subset=["Caption"])

        sia = SentimentIntensityAnalyzer()
        real_rows = []
        for _, row in df_reach.iterrows():
            caption = str(row["Caption"])
            if not caption.strip() or caption == "nan":
                continue
            score = sia.polarity_scores(caption)["compound"]
            if score >= 0.05:
                label = "Positive"
            elif score <= -0.05:
                label = "Negative"
            else:
                label = "Neutral"
            real_rows.append({
                "text": caption,
                "sentiment": label,
                "category": "Unknown",
                "source": "instagram_reach_caption",
            })
        if real_rows:
            parts.append(pd.DataFrame(real_rows))
            print(f"  Added {len(real_rows)} real captions from instagram_reach.csv")

    # Part 2: Synthetic audience comments
    df_synthetic = generate_comments(n_per_combo=50)
    parts.append(df_synthetic)
    print(f"  Added {len(df_synthetic)} synthetic audience comments")

    combined = pd.concat(parts, ignore_index=True)
    combined = combined.sample(frac=1, random_state=42).reset_index(drop=True)

    # Save for reference
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    combined.to_csv(OUTPUT_PATH, index=False)
    print(f"  Total training samples: {len(combined)}")
    print(f"  Sentiment distribution:\n{combined['sentiment'].value_counts().to_string()}")
    print(f"  Saved to: {OUTPUT_PATH}")

    return combined


if __name__ == "__main__":
    import nltk
    nltk.download("vader_lexicon", quiet=True)
    build_training_dataset()
