export function LoadingState({ label = "Loading" }) {
  return (
    <div className="flex items-center gap-3 py-12 text-sage" role="status" aria-live="polite">
      <span
        className="h-4 w-4 animate-spin rounded-full border-2 border-sage border-t-transparent"
        aria-hidden="true"
      />
      <span>{label}…</span>
    </div>
  );
}

export function ErrorState({ message, onRetry }) {
  return (
    <div
      role="alert"
      className="flex flex-col gap-3 rounded-md border border-clay/30 bg-clay/5 px-5 py-4 text-ink"
    >
      <p>
        <span className="font-medium text-clay-deep">Something went wrong.</span>{" "}
        {message}
      </p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="self-start rounded-sm border border-ink/20 px-3 py-1.5 text-sm hover:bg-ink/5"
        >
          Try again
        </button>
      )}
    </div>
  );
}

export function EmptyState({ title, description, action }) {
  return (
    <div className="flex flex-col items-start gap-2 rounded-md border border-dashed border-sage/40 px-6 py-10">
      <p className="font-display text-lg">{title}</p>
      {description && <p className="text-sage">{description}</p>}
      {action}
    </div>
  );
}
