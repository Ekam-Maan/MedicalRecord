import { useEffect, useState } from 'react';
import { analyticsAPI, TrendResponse, GraphData } from '../services/api';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

export default function Analytics() {
  const [trends, setTrends] = useState<TrendResponse | null>(null);
  const [selectedTest, setSelectedTest] = useState<string | null>(null);
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTrends();
  }, []);

  useEffect(() => {
    if (selectedTest) {
      loadGraph(selectedTest);
    }
  }, [selectedTest]);

  const loadTrends = async () => {
    try {
      const data = await analyticsAPI.getTrends();
      setTrends(data);
      if (data.trends.length > 0) {
        setSelectedTest(data.trends[0].test_name);
      }
    } catch (error) {
      console.error('Error loading trends:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadGraph = async (testName: string) => {
    try {
      const data = await analyticsAPI.getGraph(testName);
      setGraphData(data);
    } catch (error) {
      console.error('Error loading graph:', error);
    }
  };

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center">Loading...</div>
      </div>
    );
  }

  if (!trends || trends.trends.length === 0) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Analytics</h1>
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-500">
            No data available. Upload some reports to see trends and analytics.
          </p>
        </div>
      </div>
    );
  }

  const chartData = graphData
    ? {
        labels: graphData.labels,
        datasets: [
          {
            label: graphData.test_name,
            data: graphData.values,
            borderColor: 'rgb(14, 165, 233)',
            backgroundColor: 'rgba(14, 165, 233, 0.1)',
            tension: 0.1,
          },
          ...(graphData.reference_min !== undefined &&
          graphData.reference_max !== undefined
            ? [
                {
                  label: 'Reference Min',
                  data: graphData.labels.map(() => graphData.reference_min),
                  borderColor: 'rgb(34, 197, 94)',
                  borderDash: [5, 5],
                  pointRadius: 0,
                },
                {
                  label: 'Reference Max',
                  data: graphData.labels.map(() => graphData.reference_max),
                  borderColor: 'rgb(34, 197, 94)',
                  borderDash: [5, 5],
                  pointRadius: 0,
                },
              ]
            : []),
        ],
      }
    : null;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Analytics & Trends</h1>

      {/* Test Selector */}
      <div className="bg-white rounded-lg shadow p-6 mb-8">
        <h2 className="text-lg font-semibold mb-4">Select Test to View</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
          {trends.trends.map((trend) => (
            <button
              key={trend.test_name}
              onClick={() => setSelectedTest(trend.test_name)}
              className={`px-4 py-2 rounded-md text-sm font-medium ${
                selectedTest === trend.test_name
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {trend.test_name}
            </button>
          ))}
        </div>
      </div>

      {/* Graph */}
      {graphData && chartData && (
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h2 className="text-xl font-semibold mb-4">{graphData.test_name} Trend</h2>
          <div className="h-96">
            <Line
              data={chartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: {
                    position: 'top' as const,
                  },
                  title: {
                    display: true,
                    text: `${graphData.test_name} Over Time`,
                  },
                },
                scales: {
                  y: {
                    beginAtZero: false,
                  },
                },
              }}
            />
          </div>
        </div>
      )}

      {/* Trends Summary */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold mb-4">Trends Summary</h2>
        <div className="space-y-4">
          {trends.trends.map((trend) => (
            <div
              key={trend.test_name}
              className="border border-gray-200 rounded-lg p-4"
            >
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-semibold text-gray-900">{trend.test_name}</h3>
                {trend.trend_direction && (
                  <span
                    className={`px-2 py-1 text-xs font-medium rounded ${
                      trend.trend_direction === 'increasing'
                        ? 'bg-red-100 text-red-800'
                        : trend.trend_direction === 'decreasing'
                        ? 'bg-green-100 text-green-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    {trend.trend_direction}
                  </span>
                )}
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                <div>
                  <span className="text-gray-500">Data Points:</span>{' '}
                  <span className="font-medium">{trend.values.length}</span>
                </div>
                {trend.percentage_change !== null && (
                  <div>
                    <span className="text-gray-500">Change:</span>{' '}
                    <span
                      className={`font-medium ${
                        trend.percentage_change > 0
                          ? 'text-red-600'
                          : trend.percentage_change < 0
                          ? 'text-green-600'
                          : 'text-gray-600'
                      }`}
                    >
                      {trend.percentage_change > 0 ? '+' : ''}
                      {trend.percentage_change.toFixed(1)}%
                    </span>
                  </div>
                )}
                {trend.units && (
                  <div>
                    <span className="text-gray-500">Unit:</span>{' '}
                    <span className="font-medium">{trend.units}</span>
                  </div>
                )}
                {trend.reference_range && (
                  <div>
                    <span className="text-gray-500">Range:</span>{' '}
                    <span className="font-medium">{trend.reference_range}</span>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
