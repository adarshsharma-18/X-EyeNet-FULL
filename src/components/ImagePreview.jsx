export default function ImagePreview({ image, onRemove }) {
  return (
    <div className="mt-3 relative">
      <div className="relative overflow-hidden rounded-lg border-2 border-blue-200 bg-blue-50">
        <img
          src={image}
          alt="Preview"
          className="w-full h-48 object-cover"
        />
      </div>
      <button
        type="button"
        onClick={onRemove}
        className="absolute top-2 right-2 bg-red-500 hover:bg-red-600 text-white rounded-full p-1.5 transition-colors shadow-lg"
      >
        <svg
          className="w-5 h-5"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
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
