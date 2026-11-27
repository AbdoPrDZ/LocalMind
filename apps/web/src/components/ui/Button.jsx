export default function Button({ children, onClick, disabled, className = '', type = 'button' }) {
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`btn ${className} ${disabled ? 'btn-disabled' : ''}`}
    >
      {children}
    </button>
  )
}