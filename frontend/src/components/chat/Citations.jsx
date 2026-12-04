export default function Citations({ items }) {
  if (!items?.length) return null;
  return (
    <div className="citations">
      <h3>المصادر</h3>
      <ul>
        {items.map((c) => (
          <li key={c.id}>
            <details>
              <summary>
                [{c.id}] {c.source}: {c.section}
                {c.page != null && `، صفحة ${c.page}`}
              </summary>
              <p>{c.snippet}</p>
            </details>
          </li>
        ))}
      </ul>
    </div>
  );
}
