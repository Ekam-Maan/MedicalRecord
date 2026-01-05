import { useEffect, useState } from 'react';
import { analyticsAPI, RecommendationsResponse, Recommendation } from '../services/api';

export default function Recommendations() {
  const [recommendations, setRecommendations] = useState<RecommendationsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadRecommendations();
  }, []);

  const loadRecommendations = async () => {
    try {
      const data = await analyticsAPI.getRecommendations();
      setRecommendations(data);
    } catch (error) {
      console.error('Error loading recommendations:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center">Loading...</div>
      </div>
    );
  }

  if (!recommendations || recommendations.recommendations.length === 0) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Test Recommendations</h1>
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">
            No recommendations at this time. All your tests are up to date!
          </p>
        </div>
      </div>
    );
  }

  const groupedByPriority = {
    high: recommendations.recommendations.filter((r) => r.priority === 'high'),
    medium: recommendations.recommendations.filter((r) => r.priority === 'medium'),
    low: recommendations.recommendations.filter((r) => r.priority === 'low'),
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Test Recommendations</h1>
      <p className="text-gray-600 mb-8">
        Based on your test history and trends, here are our recommendations for your next blood tests.
      </p>

      {/* High Priority */}
      {groupedByPriority.high.length > 0 && (
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-red-700 mb-4 flex items-center">
            <span className="w-3 h-3 bg-red-500 rounded-full mr-2"></span>
            High Priority ({groupedByPriority.high.length})
          </h2>
          <div className="space-y-4">
            {groupedByPriority.high.map((rec, index) => (
              <RecommendationCard key={index} recommendation={rec} />
            ))}
          </div>
        </div>
      )}

      {/* Medium Priority */}
      {groupedByPriority.medium.length > 0 && (
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-yellow-700 mb-4 flex items-center">
            <span className="w-3 h-3 bg-yellow-500 rounded-full mr-2"></span>
            Medium Priority ({groupedByPriority.medium.length})
          </h2>
          <div className="space-y-4">
            {groupedByPriority.medium.map((rec, index) => (
              <RecommendationCard key={index} recommendation={rec} />
            ))}
          </div>
        </div>
      )}

      {/* Low Priority */}
      {groupedByPriority.low.length > 0 && (
        <div className="mb-8">
          <h2 className="text-xl font-semibold text-blue-700 mb-4 flex items-center">
            <span className="w-3 h-3 bg-blue-500 rounded-full mr-2"></span>
            Low Priority ({groupedByPriority.low.length})
          </h2>
          <div className="space-y-4">
            {groupedByPriority.low.map((rec, index) => (
              <RecommendationCard key={index} recommendation={rec} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function RecommendationCard({ recommendation }: { recommendation: Recommendation }) {
  const priorityColors = {
    high: 'border-red-500 bg-red-50',
    medium: 'border-yellow-500 bg-yellow-50',
    low: 'border-blue-500 bg-blue-50',
  };

  const priorityBadgeColors = {
    high: 'bg-red-100 text-red-800',
    medium: 'bg-yellow-100 text-yellow-800',
    low: 'bg-blue-100 text-blue-800',
  };

  return (
    <div className={`border-l-4 rounded-lg p-6 ${priorityColors[recommendation.priority]}`}>
      <div className="flex justify-between items-start mb-2">
        <h3 className="text-lg font-semibold text-gray-900">{recommendation.test_name}</h3>
        <span
          className={`px-3 py-1 text-xs font-medium rounded ${priorityBadgeColors[recommendation.priority]}`}
        >
          {recommendation.priority.toUpperCase()}
        </span>
      </div>
      <p className="text-gray-700 mb-3">{recommendation.reason}</p>
      {recommendation.suggested_frequency && (
        <p className="text-sm text-gray-600">
          <span className="font-medium">Suggested Frequency:</span>{' '}
          {recommendation.suggested_frequency}
        </p>
      )}
    </div>
  );
}
