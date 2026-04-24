import { getDRStageInfo } from '../utils/drStages'

export default function ResultsDisplay({ results, onNewPrediction }) {
  const drInfo = getDRStageInfo(results.dr_stage)

  let displayConfidence = results.confidence
  if (Array.isArray(results.probabilities) && results.probabilities.length > 0) {
    const probs = results.probabilities
    const stage = results.dr_stage

    if (stage <= 0) {
      displayConfidence = 1 - probs[0]
    } else if (stage >= probs.length) {
      displayConfidence = probs[probs.length - 1]
    } else {
      displayConfidence = probs[stage - 1]
    }
  }

  const confidencePercent = (displayConfidence * 100).toFixed(2)

  return (
    <div className="space-y-6">
      <div className="card p-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-6">Results</h2>

        <div className="space-y-6">
          <div className="border-l-4 border-cyan-600 pl-6 py-4 bg-cyan-50 rounded-r-lg">
            <p className="text-sm font-medium text-cyan-700 mb-1">
              Diagnosis
            </p>
            <p className="text-3xl font-bold text-cyan-900">
              Stage {results.dr_stage}
            </p>
            <p className="text-lg font-semibold text-cyan-800 mt-2">
              {drInfo.name}
            </p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 bg-gray-50 rounded-lg border border-gray-200">
              <p className="text-sm font-medium text-gray-600 mb-2">
                Confidence Score
              </p>
              <div className="flex items-baseline gap-2">
                <span className="text-2xl font-bold text-gray-900">
                  {confidencePercent}%
                </span>
              </div>
              <div className="mt-3 w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-cyan-600 h-2 rounded-full transition-all duration-500"
                  style={{ width: `${results.confidence * 100}%` }}
                />
              </div>
            </div>

            <div className="p-4 bg-gray-50 rounded-lg border border-gray-200">
              <p className="text-sm font-medium text-gray-600 mb-2">
                Risk Level
              </p>
              <p className={`text-2xl font-bold ${drInfo.colorClass}`}>
                {drInfo.risk}
              </p>
            </div>
          </div>

          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <p className="text-sm font-medium text-blue-900 mb-2">
              Clinical Information
            </p>
            <p className="text-sm text-blue-800 leading-relaxed">
              {drInfo.description}
            </p>
          </div>
        </div>
      </div>

      {results.heatmap_url && (
        <div className="card p-8">
          <h3 className="text-xl font-bold text-gray-900 mb-4">
            GradCAM Heatmap
          </h3>
          <p className="text-sm text-gray-600 mb-4">
            Visualization showing regions influencing the prediction
          </p>
          <div className="bg-gray-100 rounded-lg overflow-hidden border border-gray-200">
            <img
              src={results.heatmap_url}
              alt="GradCAM Heatmap"
              className="w-full h-auto"
            />
          </div>
        </div>
      )}

      <button
        onClick={onNewPrediction}
        className="w-full btn-secondary py-3 font-medium"
      >
        Analyze Another Image
      </button>
    </div>
  )
}
