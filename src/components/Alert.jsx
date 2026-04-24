export default function Alert({ type, message, onClose }) {
  const styles = {
    success: {
      container: 'bg-green-50 border border-green-200',
      text: 'text-green-800',
      icon: 'text-green-600',
    },
    error: {
      container: 'bg-red-50 border border-red-200',
      text: 'text-red-800',
      icon: 'text-red-600',
    },
    warning: {
      container: 'bg-yellow-50 border border-yellow-200',
      text: 'text-yellow-800',
      icon: 'text-yellow-600',
    },
  }

  const style = styles[type] || styles.success

  const icons = {
    success: (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
      />
    ),
    error: (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M12 8v4m0 4v.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
      />
    ),
    warning: (
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeWidth={2}
        d="M12 9v2m0 4v2m0 4v.01M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2z"
      />
    ),
  }

  return (
    <div className={`${style.container} rounded-lg p-4 flex items-start gap-3`}>
      <svg
        className={`w-5 h-5 flex-shrink-0 mt-0.5 ${style.icon}`}
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
      >
        {icons[type]}
      </svg>
      <p className={`${style.text} flex-1 text-sm font-medium`}>{message}</p>
      <button
        onClick={onClose}
        className={`${style.text} hover:opacity-75 flex-shrink-0 mt-0.5`}
      >
        <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M6 18L18 6M6 6l12 12"
          />
        </svg>
      </button>
    </div>
  )
}
