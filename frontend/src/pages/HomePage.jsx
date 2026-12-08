import { useEffect, useMemo, useState } from "react";
import { api } from "../api/client";
import Navbar from "../components/Navbar";
import ContentRow from "../components/ContentRow";

export default function HomePage() {
  const [allContent, setAllContent] = useState([]);
  const [genres, setGenres] = useState([]);
  const [watchHistory, setWatchHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const [contentRes, genresRes, historyRes] = await Promise.all([
          api.get("/content"),
          api.get("/genres"),
          api.get("/watch-history")
        ]);
        setAllContent(contentRes.data);
        setGenres(genresRes.data);
        setWatchHistory(historyRes.data);
      } catch (err) {
        setError(err.response?.data?.detail || "Failed to load dashboard data.");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const continueWatchingItems = useMemo(
    () =>
      watchHistory.map((item) => ({
        id: item.content_id,
        title: item.title,
        thumbnail_url: item.thumbnail_url,
        genres: `Progress: ${Math.floor(item.progress_seconds / 60)} min`
      })),
    [watchHistory]
  );

  const contentByGenre = useMemo(() => {
    return genres.map((genre) => ({
      title: genre.name,
      items: allContent.filter((item) => (item.genres || "").toLowerCase().includes(genre.name.toLowerCase()))
    }));
  }, [allContent, genres]);

  return (
    <div className="page">
      <Navbar />
      <main className="main-content">
        <section className="hero">
          <h1>Unlimited Movies, Series, and Campus Stories.</h1>
          <p>Track your watch history, resume from where you left, and manage subscriptions.</p>
        </section>
        {loading && <p>Loading content...</p>}
        {error && <p className="error-text">{error}</p>}
        {!loading && <ContentRow title="Trending Now" items={allContent} />}
        {!loading && continueWatchingItems.length > 0 && (
          <ContentRow title="Continue Watching" items={continueWatchingItems} />
        )}
        {contentByGenre.map((group) =>
          group.items.length ? <ContentRow key={group.title} title={group.title} items={group.items} /> : null
        )}
      </main>
    </div>
  );
}
