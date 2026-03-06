"use client";

type Props = {
  title: string;
  subtitle: string;
  icon: string;
  accentClass: string;
  defaultOpen?: boolean;
  children: React.ReactNode;
};

export default function AccordionPanel({
  title,
  subtitle,
  icon,
  accentClass,
  defaultOpen = false,
  children,
}: Props) {
  return (
    <details className="panel" open={defaultOpen}>
      <summary className="panelSummary">
        <div className={`panelIcon ${accentClass}`}>{icon}</div>
        <div>
          <h3>{title}</h3>
          <p>{subtitle}</p>
        </div>
      </summary>
      <div className="panelBody">{children}</div>
    </details>
  );
}
