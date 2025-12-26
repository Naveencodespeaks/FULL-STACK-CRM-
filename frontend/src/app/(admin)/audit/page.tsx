export default function AuditPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Audit Logs</h1>
      <div className="bg-white rounded-lg shadow">
        <div className="p-6">
          <div className="flex space-x-4">
            <input
              type="date"
              className="border border-gray-300 rounded-md px-3 py-2"
              placeholder="From Date"
            />
            <input
              type="date"
              className="border border-gray-300 rounded-md px-3 py-2"
              placeholder="To Date"
            />
            <button className="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700">
              Filter
            </button>
          </div>
        </div>
        <div className="border-t">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Timestamp</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">User</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Resource</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Details</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="px-6 py-4 text-sm text-gray-900">2024-01-01 10:30:00</td>
                <td className="px-6 py-4 text-sm text-gray-900">admin@example.com</td>
                <td className="px-6 py-4 text-sm text-gray-900">CREATE</td>
                <td className="px-6 py-4 text-sm text-gray-900">User</td>
                <td className="px-6 py-4 text-sm text-gray-900">Created new user: john@example.com</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}