export default function ExitsPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Employee Exits</h1>
      <div className="bg-white rounded-lg shadow">
        <div className="p-6">
          <button className="bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700">
            Process Exit
          </button>
        </div>
        <div className="border-t">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Employee</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Exit Date</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Reason</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="px-6 py-4 text-sm text-gray-900">Jane Smith</td>
                <td className="px-6 py-4 text-sm text-gray-900">2024-02-15</td>
                <td className="px-6 py-4 text-sm text-gray-900">Resignation</td>
                <td className="px-6 py-4 text-sm text-gray-900">In Progress</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}