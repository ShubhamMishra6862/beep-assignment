import { useState, useEffect } from 'react';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const PAGE_SIZE = 10;

export default function App() {
  const [jobs, setJobs] = useState([]);
  const [cities, setCities] = useState([]);
  const [cityFilter, setCityFilter] = useState('');
  const [search, setSearch] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [page, setPage] = useState(1);
  const [gotoPageInput, setGotoPageInput] = useState('1');
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);
  const [loading, setLoading] = useState(true);

  const handleSearch = () => {
    setSearchQuery(search);
    setPage(1);
  };

  const resetToHome = () => {
    setCityFilter('');
    setSearch('');
    setSearchQuery('');
    setPage(1);
    setGotoPageInput('');
  };

  const handleGotoPage = (e) => {
    e.preventDefault();
    const num = parseInt(gotoPageInput, 10);
    if (isNaN(num) || num < 1 || num > totalPages) {
      // Invalid page number — reset input to current page
      setGotoPageInput(String(page));
      return;
    }
    setPage(num);
    setGotoPageInput(String(num));
  };

  // Load jobs from backend with filters + pagination
  useEffect(() => {
  setGotoPageInput(String(page));
}, [page]);

  useEffect(() => {
    const url = new URL(`${API_URL}/jobs`);
    url.searchParams.set('fresher', 'true');
    if (cityFilter) url.searchParams.set('city', cityFilter);
    if (searchQuery) url.searchParams.set('q', searchQuery);
    url.searchParams.set('page', String(page));
    url.searchParams.set('page_size', String(PAGE_SIZE));

    setLoading(true);
    fetch(url)
      .then((res) => res.json())
      .then((data) => {
        setJobs(data.jobs || []);
        setTotal(data.total || 0);
        setTotalPages(data.total_pages || 0);
        setLoading(false);
      })
      .catch((err) => {
        console.error('Failed to load jobs:', err);
        setLoading(false);
      });
  }, [cityFilter, searchQuery, page]);

  // Load unique cities from dedicated endpoint
  useEffect(() => {
    fetch(`${API_URL}/cities`)
      .then((res) => res.json())
      .then((data) => {
        setCities(data.cities || []);
      })
      .catch((err) => {
        console.error('Failed to load cities:', err);
      });
  }, []);

  // Reset to page 1 when filters change
  useEffect(() => {
    setPage(1);
  }, [cityFilter, searchQuery]);

  if (loading) {
    return (
      <div className="min-h-screen bg-white flex items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-bee-yellow"></div>
        <span className="ml-3 text-gray-600 text-sm">Loading jobs...</span>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-white text-gray-900 font-sans antialiased">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-4 py-4">
        <div className="max-w-sm mr-auto">
          <h1 className="text-xl font-bold text-gray-900 flex items-center gap-2">
            Job Feed
          </h1>
          <p className="text-gray-500 text-xs mt-1">Fresher-only jobs</p>
          <button
            onClick={resetToHome}
            className="text-xs font-medium text-bee-dark hover:text-bee-dark hover:underline mt-1"
          >
            Home
          </button>
        </div>
      </header>

      {/* Filters */}
      <div className="px-4 py-4 space-y-4">
        <div className="flex flex-wrap gap-4">
          <div className="flex-1 min-w-0 flex flex-col gap-2">
            <label className="block text-xs font-medium text-gray-500 mb-1">
              City
            </label>
            <select
              value={cityFilter}
              onChange={(e) => setCityFilter(e.target.value)}
              className="w-full px-3 py-2 bg-white border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-bee-yellow"
            >
              <option value="">All Cities</option>
              {cities.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
          <div className="flex-1 min-w-0 flex flex-col gap-2">
            <label className="block text-xs font-medium text-gray-500 mb-1">
              Search role
            </label>
            <div className="flex gap-2">
              <input
                type="text"
                placeholder="e.g. analyst, developer"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                className="flex-1 min-w-0 px-3 py-2 bg-white border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-bee-yellow"
              />
              <button
                onClick={handleSearch}
                className="px-4 py-2 bg-bee-yellow text-bee-dark font-medium rounded-md hover:bg-yellow-400 transition-colors text-sm whitespace-nowrap"
              >
                Search
              </button>
            </div>
          </div>
        </div>

        <div className="flex justify-between items-center text-xs text-gray-500">
          <span>{total} jobs found</span>
          {totalPages > 0 && (
            <span>Page {page} of {totalPages}</span>
          )}
        </div>

        {/* Job cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {jobs.map((job) => (
            <div key={job.id} className="bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden border-l-4 border-bee-yellow">
              <div className="p-4">
                <div className="flex justify-between items-start mb-2">
                  <h2 className="text-lg font-bold text-gray-900 leading-tight">
                    {job.title}
                  </h2>
                  <span className="bg-yellow-100 text-bee-dark text-xs font-medium px-2 py-1 rounded">
                    {job.city}
                  </span>
                </div>
                <p className="text-gray-600 text-sm mb-3">{job.company}</p>
                <div className="flex flex-wrap gap-2 text-xs text-gray-500 mb-4">
                  <span>{job.experience}</span>
                  <span className="w-px h-3 bg-gray-300 self-center"></span>
                  <span>{job.posted_on}</span>
                </div>
                <a
                  href={job.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="block w-full text-center bg-bee-yellow hover:bg-yellow-400 text-bee-dark font-medium py-2 px-4 rounded-md transition-colors text-sm"
                >
                  Apply
                </a>
              </div>
            </div>
          ))}
        </div>

        {jobs.length === 0 && (
          <div className="text-center py-12 text-gray-500 text-sm">
            No jobs found matching your filters.
          </div>
        )}

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="mt-6 flex flex-col items-center gap-4">
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage((p) => Math.max(p - 1, 1))}
                disabled={page === 1}
                className="px-4 py-2 text-sm font-medium border rounded-md
                  disabled:opacity-50 disabled:cursor-not-allowed
                  {page === 1 ? 'border-gray-300 text-gray-400 bg-gray-50' : 'border-bee-yellow text-bee-dark bg-white hover:bg-yellow-50'}"
              >
                Prev
              </button>
              <form onSubmit={handleGotoPage} className="flex items-center gap-2">
                <span className="text-sm text-gray-600">Page</span>
                <input
                  type="number"
                  defaultValue= {gotoPageInput}
                  value={gotoPageInput}
                  onChange={(e) => setGotoPageInput(e.target.value)}
                  min="1"
                  max={totalPages}
                  className="w-12 h-8 px-2 text-sm border border-gray-300 rounded-md text-center focus:outline-none focus:ring-2 focus:ring-bee-yellow"
                />
                <span className="text-sm text-gray-600">of</span>
                <span className="text-sm font-medium text-gray-700">{totalPages}</span>
                <button type="submit" className="px-3 py-1.5 bg-bee-yellow text-bee-dark text-sm font-medium rounded-md hover:bg-yellow-400 transition-colors">
                  Go
                </button>
              </form>
              <button
                onClick={() => setPage((p) => Math.min(p + 1, totalPages))}
                disabled={page >= totalPages}
                className="px-4 py-2 text-sm font-medium border rounded-md
                  disabled:opacity-50 disabled:cursor-not-allowed
                  {page >= totalPages ? 'border-gray-300 text-gray-400 bg-gray-50' : 'border-bee-yellow text-bee-dark bg-white hover:bg-yellow-50'}"
              >
                Next
              </button>
            </div>
            <span className="text-xs text-gray-500">
              Page {page} of {totalPages}
            </span>
          </div>
        )}
      </div>
    </div>
  );
}