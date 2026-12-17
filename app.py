"""Offline browser UI for the content-based recommender."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlsplit, urlencode
from recommender import MovieRecommender

model = MovieRecommender()

CSS = """
*{box-sizing:border-box}body{margin:0;background:#11151d;color:#f7f7f9;font:16px/1.55 system-ui,sans-serif}
main{max-width:1024px;margin:auto;padding:35px 24px 48px}header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #2e3542;padding-bottom:18px}.brand{font-size:20px;font-weight:800;letter-spacing:-.6px;color:#e8b771}.library{font-size:13px;color:#b0b9ca}
h1{margin:32px 0 7px;font-size:clamp(30px,5vw,47px);line-height:1.05;letter-spacing:-1.6px}p{color:#b0b9ca;margin:6px 0 20px}.search{background:#1b222e;border:1px solid #343e4e;padding:22px;border-radius:14px;margin:27px 0}
.forms{display:grid;grid-template-columns:1fr 1fr;gap:20px}.forms form+form{border-left:1px solid #3b4452;padding-left:20px}label{display:block;font-weight:650;margin-bottom:7px}input{width:100%;background:#10151e;color:#f7f7f9;border:1px solid #566174;border-radius:8px;padding:12px;font:inherit}input:focus,button:focus-visible,a:focus-visible{outline:2px solid #e8b771;outline-offset:2px}button{width:100%;margin-top:10px;background:#e8b771;color:#171b24;border:0;border-radius:8px;padding:11px 14px;font:inherit;font-weight:750;cursor:pointer}.secondary{background:#394658;color:#fff}
.examples{margin-top:18px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}.examples span{font-size:13px;color:#b0b9ca}.chip{display:inline-block;padding:6px 10px;border:1px solid #49566a;border-radius:20px;color:#e7edf6;text-decoration:none;font-size:13px}
h2{font-size:26px;letter-spacing:-.6px;margin:28px 0 13px}.selected{font-size:14px;color:#c7d0dc}.results{display:grid;gap:10px}.movie{background:#1b222e;border:1px solid #343e4e;border-radius:12px;display:grid;grid-template-columns:56px 1fr 110px;align-items:center;gap:16px;padding:16px}.rank{font-size:25px;font-weight:750;color:#e8b771;text-align:center;background:#252e3c;padding:12px 0;border-radius:8px}.movie h3{margin:0;font-size:18px}.movie h3 a{color:#f7f7f9;text-decoration:none}.movie h3 a:hover{text-decoration:underline}.meta{font-size:13px;color:#e8b771;margin:3px 0}.movie p{margin:5px 0 0;font-size:14px}.score{text-align:right;font-size:22px;font-weight:750;color:#e8b771}.score small{display:block;font-size:12px;font-weight:400;color:#b0b9ca}.notice{border:1px solid #596579;border-radius:10px;padding:15px;color:#e7edf6}.foot{margin-top:30px;border-top:1px solid #2e3542;padding-top:16px;font-size:13px;color:#b0b9ca}
@media(max-width:650px){main{padding:22px 14px}.forms{grid-template-columns:1fr}.forms form+form{border-left:0;padding-left:0;border-top:1px solid #3b4452;padding-top:15px}.movie{grid-template-columns:42px 1fr;gap:10px}.score{grid-column:2;text-align:left;font-size:15px}.score small{display:inline;margin-left:6px}.rank{font-size:19px}.library{display:none}}
"""
def render(movie="", query="", error=""):
    selected = None
    results = []
    if not error:
        try:
            if movie:
                selected, results = model.recommend(movie)
            elif query:
                results = model.search_description(query)
        except ValueError as exc:
            error = str(exc)
    options = "".join(f'<option value="{escape(m["title"], quote=True)}"></option>'
                      for m in sorted(model.movies, key=lambda x:x["title"].lower()))
    examples = "".join(f'<a class="chip" href="/?{urlencode({"movie": title})}">{escape(title)}</a>'
                       for title in ("Inception", "3 Idiots", "Avengers: Endgame", "Toy Story", "RRR"))
    if error:
        body = f'<p class="notice" role="alert">{escape(error)}</p>'
    elif movie or query:
        heading = f'Movies similar to {escape(selected["title"])}' if selected else f'Matches for “{escape(query)}”'
        source = (f'<p class="selected">{escape(selected["genres"])} · {escape(selected["year"])} — {escape(selected["description"])}</p>'
                  if selected else "")
        cards = []
        for rank, (m, score) in enumerate(results, 1):
            url = "/?" + urlencode({"movie":m["title"]})
            cards.append(f'<article class="movie"><div class="rank">{rank:02}</div><div><h3><a href="{escape(url, quote=True)}">{escape(m["title"])}</a></h3><div class="meta">{escape(m["year"])} · {escape(m["genres"])}</div><p>{escape(m["description"])}</p></div><div class="score">{score:.3f}<small>similarity / 1</small></div></article>')
        body = f'<h2>{heading}</h2>{source}<section class="results">{"".join(cards)}</section>'
        if not results:
            body += '<p class="notice">No matching features found. Try another movie or more descriptive English words.</p>'
    else:
        body = '<h2>Find your next film</h2><p>Select a film from the catalogue or describe what you want to watch. Up to five recommendations will appear here.</p>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CineMatch | Movie Recommendation</title><style>{CSS}</style></head><body><main><header><div class="brand">CineMatch</div><div class="library">{len(model.movies)} movies in catalogue</div></header>
<h1>Find movies you’ll love.</h1><p>Discover similar movies using NLP-powered content matching.</p>
<section class="search"><div class="forms"><form action="/" method="get"><label for="movie">Choose a movie</label><input id="movie" name="movie" list="movies" required autocomplete="off" maxlength="200" value="{escape(movie, quote=True)}" placeholder="Type a movie title"><datalist id="movies">{options}</datalist><button>Recommend movies</button></form><form method="get" action="/"><label for="query">Describe your mood or story</label><input id="query" name="query" required maxlength="250" value="{escape(query, quote=True)}" placeholder="e.g. space adventure or college friendship"><button class="secondary">Find by description</button></form></div><div class="examples"><span>Try:</span>{examples}</div></section>
{body}<footer class="foot">Academic project using TF-IDF and cosine similarity. Scores measure text similarity, not ratings or prediction accuracy. Catalogue contains original editorial summaries of selected movies.</footer></main></body></html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":
            self.send_error(404)
            return
        params = parse_qs(url.query)
        movie = params.get("movie", [""])[0].strip()
        query = params.get("query", [""])[0].strip()
        invalid = len(movie)>200 or len(query)>250 or (movie and query)
        page = render(movie[:200], query[:250], "Enter one valid search at a time." if invalid else "")
        data = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

if __name__ == "__main__":
    print(f"Loaded {len(model.movies)} movies. Open http://localhost:8000 in your browser.", flush=True)
    try:
        with HTTPServer(("127.0.0.1", 8000), Handler) as server:
            server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
