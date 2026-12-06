from flask import Flask, render_template, request
import feedparser 
import os

app = Flask(__name__)

NEWS_FEEDS = [
    ("Joy Online", "https://www.myjoyonline.com/feed/"),
    ("BBC Sports", "https://feeds.bbci.co.uk/sport/football/rss.xml"),
    ("Sky Sports", "https://www.skysports.com/rss/11095"),
    ("The Guardian", "https://www.theguardian.com/football/rss")
]


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")
@app.route("/terms") 
def terms():
    return render_template("terms.html")  


@app.route("/")
def home():
    search_query = request.args.get("search", "").strip().lower()
    category_filter = request.args.get("category", " ").strip()
    stories = []
    for source_name, feed_url in NEWS_FEEDS:
        feed = feedparser.parse(feed_url)
        print("SOURCE:", source_name)
        print("ARTICLES:", len(feed.entries))
        for article in feed.entries:
            image_url = ""

            if article.get("media_thumbnail"):
                image_url = article.media_thumbnail[0].get("url", "")
            elif article.get("media_content"):
                image_url = article.media_content[0].get("url", "")            
            stories.append({
                "title": article.get("title", "Untitled"),
                "image": image_url,
                "summary": article.get("summary", " "),
                "link": article.get("link", "#"),
                "published": article.get("published", " "),
                "source": source_name
            })
    print("TOTAL STORIES:", len(stories))        
    for story in stories:
        print("HEADLINE", story["title"])    
    if search_query:
        stories = [
            story for story in stories
            if search_query in(
                story["title"] + " " + story["summary"]
            ).lower()    
        ]
    print("SEARCH WORD:", search_query)
    print("STORIES FOUND:", len(stories))   
    categories = {
        "Politics": [],
        "Entertainment": [],
        "Sports": [],
        "Technology": []
    }

    for story in stories:
        title = story["title"].lower()

        if any(word in title for word in ["government", "president", "election", "politics", "minister"]):
            categories["Politics"].append(story)

        elif any(word in title for word in ["music", "movie", "celebrity", "artist", "entertainment"]):
            categories["Entertainment"].append(story)

        elif any(word in title for word in ["football", "sports", "match", "player", "premier league"]):
            categories["Sports"].append(story)

        elif any(word in title for word in ["technology", "tech", "digital", "internet", "artificial intelligence", "AI", "software", "smartphone", "cybersecurity", "computer", "robot", "Google", "Microsoft", "Apple"]):
            categories["Technology"].append(story)
    if category_filter:
        stories = categories.get(category_filter, [])        
    return render_template(
        "index.html",
        stories=stories,
        categories=categories,
        search_query=search_query,
    )  

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 500)), debug=False)