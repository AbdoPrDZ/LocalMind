export default function Card({ children, className = '', header }) {
  return (
    <div className={`ui-card ${className}`}>
      {header && <div className="ui-card-header">{header}</div>}
      <div className="ui-card-body">{children}</div>
    </div>
  )
}