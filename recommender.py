"""Content-based movie recommendation using TF-IDF and cosine similarity."""
import csv
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE = Path(__file__).resolve().parent

def clean_text(text):
    return " ".join(re.sub(r"[^a-z0-9\s-]", " ", text.lower()).split())

def load_movies():
    with (BASE / "movies.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

class MovieRecommender:
    def __init__(self):
        self.movies = load_movies()
        # Include genre tokens as well as the original plot summaries.
        corpus = [clean_text(m["genres"] + " " + m["genres"] + " " + m["description"]) for m in self.movies]
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(corpus)
        self.lookup = {m["title"].casefold(): i for i, m in enumerate(self.movies)}

    def recommend(self, movie_title, count=5):
        idx = self.lookup.get(movie_title.strip().casefold())
        if idx is None:
            raise ValueError("Select a movie from the catalogue.")
        scores = cosine_similarity(self.matrix[idx], self.matrix).ravel()
        ranked = sorted((i for i in range(len(scores)) if i != idx and scores[i] > 0),
                        key=lambda i: (-scores[i], self.movies[i]["title"]))
        return self.movies[idx], [(self.movies[i], float(scores[i])) for i in ranked[:count]]

    def search_description(self, query, count=5):
        query_features = self.vectorizer.transform([clean_text(query)])
        if not query_features.nnz:
            return []
        scores = cosine_similarity(query_features, self.matrix).ravel()
        ranked = sorted((i for i in range(len(scores)) if scores[i] > 0),
                        key=lambda i: (-scores[i], self.movies[i]["title"]))
        return [(self.movies[i], float(scores[i])) for i in ranked[:count]]

if __name__ == "__main__":
    model = MovieRecommender()
    print("Movies:", len(model.movies), "| TF-IDF features:", model.matrix.shape[1])
    for title in ["Inception", "3 Idiots", "Toy Story"]:
        selected, recommendations = model.recommend(title)
        print("\nRecommendations for", selected["title"])
        for movie, score in recommendations:
            print(f"  {movie['title']} ({movie['year']}) — {score:.3f} similarity")
    while True:
        try:
            title = input("\nMovie title (Enter to quit): ").strip()
        except EOFError:
            break
        if not title:
            break
        try:
            _, recommendations = model.recommend(title)
            for movie, score in recommendations:
                print(f"{movie['title']} — {score:.3f}")
        except ValueError as error:
            print(error)
