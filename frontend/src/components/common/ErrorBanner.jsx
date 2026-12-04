export default function ErrorBanner({ message, onRetry }) {
  return (
    <div className="error" role="alert">
      <span>{message}</span>
      <button type="button" onClick={onRetry}>
        إعادة المحاولة
      </button>
    </div>
  );
}
