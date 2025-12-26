export default function ITTicketsPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">IT Tickets</h1>
      <div className="bg-white rounded-lg shadow">
        <div className="border-t">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">ID</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Title</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Priority</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Assigned To</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="px-6 py-4 text-sm text-gray-900">#IT001</td>
                <td className="px-6 py-4 text-sm text-gray-900">Network Issue</td>
                <td className="px-6 py-4 text-sm text-gray-900">High</td>
                <td className="px-6 py-4 text-sm text-gray-900">Tech Team</td>
                <td className="px-6 py-4 text-sm text-gray-900">In Progress</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}