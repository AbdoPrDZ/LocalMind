export default function Input({ value, onChange, placeholder, disabled, type = 'text', onKeyDown }) {
  return (
    <input
      type={type}
      value={value}
      onChange={onChange}
      onKeyDown={onKeyDown}
      placeholder={placeholder}
      disabled={disabled}
      className="ui-input"
    />
  )
}