type StateMessageProps = {
  title: string;
  description?: string;
};

export function StateMessage({ title, description }: StateMessageProps) {
  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4">
      <p className="font-medium">{title}</p>
      {description ? <p className="mt-1 text-sm text-slate-600">{description}</p> : null}
    </div>
  );
}
