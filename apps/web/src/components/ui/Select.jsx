export default function Select({ value, onChange, options, placeholder }) {
  return (
    <select value={value} onChange={onChange} className="ui-select">
      <option value="">{placeholder || 'Select...'}</option>
      {options.map((opt) => (
        <option key={opt.value || opt} value={opt.value || opt}>
          {opt.label || opt}
        </option>
      ))}
    </select>
  )
}