# Graph NetworkX: Genre Affinity Model

**English** · [Español](README.es.md)

Desktop app (Tkinter) that models a user's movie-genre preferences as a **weighted bipartite graph**. The user swipes through popular movies from the TMDB API; each "like" increases the weight of the edge between the user and that movie's genres, and the result is shown as an affinity matrix and a NetworkX graph.

## Features

- **Swipe interface:** like or dislike movies by dragging the poster (Tkinter + Pillow).
- **Affinity matrix:** a pandas DataFrame of user × genre weights, updated on every like.
- **Graph view:** a user node connected to genre nodes, with edge width proportional to affinity (NetworkX + Matplotlib).
- **Recommendations:** suggests popular movies from the user's top genres.

## How it works

1. Movies and genres are fetched from the TMDB API.
2. Each like adds weight to the genres of that movie in the affinity matrix.
3. At the end, the app shows the matrix, the weighted graph and genre-based recommendations.

This project was the graph-modeling first step for [Swipe & Watch](https://github.com/valeriaflorezs/Swipe-Watch), where the same affinity logic is combined with k-Nearest Neighbors.

## Tech stack

Python 3 · Tkinter · pandas · NetworkX · Matplotlib · Requests · Pillow · TMDB API

## Getting started

```bash
pip install requests pandas matplotlib networkx pillow
export TMDB_API_KEY=your_tmdb_api_key   # Windows PowerShell: $env:TMDB_API_KEY="..."
python main.py
```

## Project structure

```
main.py   # TMDB client, Tkinter app, affinity matrix and graph
```

## Author

**Valeria Florez Sarmiento** · [GitHub](https://github.com/valeriaflorezs)
