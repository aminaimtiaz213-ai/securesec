export default function GlassCard({ children, className = '', title, glow = false }) {
  return (
    <div className={`${glow ? 'glass-card-glow' : 'glass-card'} p-6 ${className}`}>
      {title && <h2 className="text-lg font-semibold mb-4 text-text-primary">{title}</h2>}
      {children}
    </div>
  );
}
