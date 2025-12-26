export default function SLAPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">SLA Management</h1>
      <div className="bg-white rounded-lg shadow">
        <div className="p-6">
          <button className="bg-yellow-600 text-white px-4 py-2 rounded-md hover:bg-yellow-700">
            Create SLA
          </button>
        </div>
        <div className="border-t">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">SLA Name</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Priority</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Response Time</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Resolution Time</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="px-6 py-4 text-sm text-gray-900">Critical IT Issues</td>
                <td className="px-6 py-4 text-sm text-gray-900">High</td>
                <td className="px-6 py-4 text-sm text-gray-900">1 hour</td>
                <td className="px-6 py-4 text-sm text-gray-900">4 hours</td>
                <td className="px-6 py-4 text-sm text-gray-900">Active</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}