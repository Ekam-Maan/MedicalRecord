import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { reportsAPI, analyticsAPI, Report, TrendResponse, RecommendationsResponse } from '../services/api';
import { format } from 'date-fns';

export default function Dashboard() {
  const [reports, setReports] = useState<Report[]>([]);
  const [trends, setTrends] = useState<TrendResponse | null>(null);
  const [recommendations, setRecommendations] = useState<RecommendationsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [reportsData, trendsData, recommendationsData] = await Promise.all([
        reportsAPI.getAll(),
        analyticsAPI.getTrends(),
        analyticsAPI.getRecommendations(),
      ]);
      setReports(reportsData);
      setTrends(trendsData);
      setRecommendations(recommendationsData);
    } catch (error) {
      console.error('Error loading data:', error);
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

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Dashboard</h1>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-500">Total Reports</h3>
          <p className="text-3xl font-bold text-primary-600">{reports.length}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-500">Tests Tracked</h3>
          <p className="text-3xl font-bold text-primary-600">{trends?.summary.total_tests || 0}</p>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-medium text-gray-500">Recommendations</h3>
          <p className="text-3xl font-bold text-primary-600">
            {recommendations?.recommendations.length || 0}
          </p>
        </div>
      </div>

      {/* Recent Reports */}
      <div className="bg-white rounded-lg shadow mb-8">
        <div className="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
          <h2 className="text-xl font-semibold text-gray-900">Recent Reports</h2>
          <Link
            to="/reports"
            className="text-primary-600 hover:text-primary-700 font-medium"
          >
            View All
          </Link>
        </div>
        <div className="p-6">
          {reports.length === 0 ? (
            <div className="text-center py-8">
              <p className="text-gray-500 mb-4">No reports yet</p>
              <Link
                to="/reports"
                className="inline-block bg-primary-600 text-white px-4 py-2 rounded-md hover:bg-primary-700"
              >
                Upload Your First Report
              </Link>
            </div>
          ) : (
            <div className="space-y-4">
              {reports.slice(0, 5).map((report) => (
                <div
                  key={report.id}
                  className="flex justify-between items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50"
                >
                  <div>
                    <h3 className="font-medium text-gray-900">{report.file_name}</h3>
                    <p className="text-sm text-gray-500">
                      {format(new Date(report.report_date), 'MMM dd, yyyy')} •{' '}
                      {report.test_results.length} tests
                    </p>
                  </div>
                  <Link
                    to={`/reports`}
                    className="text-primary-600 hover:text-primary-700 text-sm font-medium"
                  >
                    View →
                  </Link>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Top Recommendations */}
      {recommendations && recommendations.recommendations.length > 0 && (
        <div className="bg-white rounded-lg shadow">
          <div className="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
            <h2 className="text-xl font-semibold text-gray-900">Top Recommendations</h2>
            <Link
              to="/recommendations"
              className="text-primary-600 hover:text-primary-700 font-medium"
            >
              View All
            </Link>
          </div>
          <div className="p-6">
            <div className="space-y-4">
              {recommendations.recommendations.slice(0, 3).map((rec, index) => (
                <div
                  key={index}
                  className={`p-4 border-l-4 rounded ${
                    rec.priority === 'high'
                      ? 'border-red-500 bg-red-50'
                      : rec.priority === 'medium'
                      ? 'border-yellow-500 bg-yellow-50'
                      : 'border-blue-500 bg-blue-50'
                  }`}
                >
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-medium text-gray-900">{rec.test_name}</h3>
                      <p className="text-sm text-gray-600 mt-1">{rec.reason}</p>
                    </div>
                    <span
                      className={`px-2 py-1 text-xs font-medium rounded ${
                        rec.priority === 'high'
                          ? 'bg-red-100 text-red-800'
                          : rec.priority === 'medium'
                          ? 'bg-yellow-100 text-yellow-800'
                          : 'bg-blue-100 text-blue-800'
                      }`}
                    >
                      {rec.priority}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
