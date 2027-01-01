// The round mark before a line of a list.
export default function Dot({ className = "bg-seal" }: { className?: string }) {
  return <span aria-hidden="true" className={`mt-[0.7em] size-1.5 shrink-0 rounded-full ${className}`} />;
}
