export default function LessonNav({ index, total, onChange }) {
  return (
    <nav className="nav" aria-label="التنقل بين أقسام الدرس">
      <button type="button" disabled={index === 0} onClick={() => onChange(index - 1)}>
        السابق
      </button>
      <span>
        {index + 1} / {total}
      </span>
      <button type="button" disabled={index === total - 1} onClick={() => onChange(index + 1)}>
        التالي
      </button>
    </nav>
  );
}
