import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import Navbar from "../components/Navbar";

export default function WatchPage() {
  const { contentId } = useParams();
  const navigate = useNavigate();
  const [content, setContent] = useState(null);
  const [selectedEpisode, setSelectedEpisode] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        const { data } = await api.get(`/content/${contentId}`);
        setContent(data);
        if (data.episodes?.length) setSelectedEpisode(data.episodes[0]);
      } catch (err) {
        setError(err.response?.data?.detail || "Failed to load content");
      }
    };
    load();
  }, [contentId]);

  const updateProgress = async (completed = false) => {
    try {
      await api.post("/watch-history", {
        content_id: Number(contentId),
        episode_id: selectedEpisode?.id || null,
        progress_seconds: completed ? 3600 : 600,
        completed
      });
    } catch {
      setError("Unable to update watch history.");
    }
  };

  if (!content) {
    return (
      <div className="page">
        <Navbar />
        <main className="main-content">{error || "Loading..."}</main>
      </div>
    );
  }

  const streamUrl = selectedEpisode?.video_url || content.video_url;

  return (
    <div className="page">
      <Navbar />
      <main className="main-content">
        <button className="link-btn" onClick={() => navigate(-1)}>
          ← Back
        </button>
        <h1>{content.title}</h1>
        <p>{content.description}</p>
        {error && <p className="error-text">{error}</p>}
        <video controls width="100%" className="video-player" onPlay={() => updateProgress(false)}>
          <source src={streamUrl} type="video/mp4" />
          Your browser does not support video playback.
        </video>
        <button className="primary-btn" onClick={() => updateProgress(true)}>
          Mark as Completed
        </button>

        {content.episodes?.length > 0 && (
          <section className="episodes">
            <h2>Episodes</h2>
            {content.episodes.map((ep) => (
              <button
                key={ep.id}
                className={`episode-item ${selectedEpisode?.id === ep.id ? "active" : ""}`}
                onClick={() => setSelectedEpisode(ep)}
              >
                S{ep.season_number}E{ep.episode_number} - {ep.title}
              </button>
            ))}
          </section>
        )}
      </main>
    </div>
  );
}
