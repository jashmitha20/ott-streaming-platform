import { Link } from "react-router-dom";

export default function ContentRow({ title, items }) {
  return (
    <section className="content-row">
      <h2>{title}</h2>
      <div className="content-row__grid">
        {items.map((item) => (
          <Link to={`/watch/${item.id}`} className="card" key={item.id}>
            <img src={item.thumbnail_url} alt={item.title} />
            <div className="card__body">
              <h3>{item.title}</h3>
              <p>{item.genres || item.content_type}</p>
            </div>
          </Link>
        ))}
      </div>
    </section>
  );
}
