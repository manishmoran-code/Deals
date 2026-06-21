from flask import Flask, jsonify
from flask_cors import CORS
import feedparser
import os

app = Flask(__name__)
CORS(app)

RSS_SOURCES = [
    {"name": "Electronics", "url": "https://www.amazon.in/gp/rss/bestsellers/electronics", "emoji": "📱"},
    {"name": "Kitchen", "url": "https://www.amazon.in/gp/rss/bestsellers/kitchen", "emoji": "🍳"},
    {"name": "Fashion", "url": "https://www.amazon.in/gp/rss/bestsellers/apparel", "emoji": "👗"},
    {"name": "Beauty", "url": "https://www.amazon.in/gp/rss/bestsellers/beauty", "emoji": "💄"},
    {"name": "Books", "url": "https://www.amazon.in/gp/rss/bestsellers/books", "emoji": "📚"},
    {"name": "Toys", "url": "https://www.amazon.in/gp/rss/bestsellers/toys", "emoji": "🧸"},
]

def parse_price(text):
    import re
    matches = re.findall(r'[\d,]+', text.replace('₹', '').replace('Rs.', ''))
    prices = [int(m.replace(',', '')) for m in matches if m.replace(',', '').isdigit() and int(m.replace(',', '')) > 10]
    return prices

@app.route("/deals")
def get_deals():
    all_deals = []
    for src in RSS_SOURCES:
        try:
            feed = feedparser.parse(src["url"])
            for i, entry in enumerate(feed.entries[:8]):
                title = entry.get("title", "Amazon Deal")[:80]
                link = entry.get("link", "")
                summary = entry.get("summary", "")
                prices = parse_price(summary)
                deal_price = min(prices) if prices else None
                orig_price = max(prices) if len(prices) > 1 else (int(deal_price * 1.5) if deal_price else None)
                discount = round((1 - deal_price / orig_price) * 100) if deal_price and orig_price and orig_price > deal_price else None
                if link:
                    all_deals.append({
                        "id": f"{src['name']}_{i}",
                        "title": title,
                        "category": src["name"],
                        "emoji": src["emoji"],
                        "url": link,
                        "dealPrice": deal_price,
                        "originalPrice": orig_price,
                        "discount": discount,
                        "source": "rss"
                    })
        except Exception as e:
            print(f"Error {src['name']}: {e}")
    return jsonify({"deals": all_deals, "count": len(all_deals)})

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
