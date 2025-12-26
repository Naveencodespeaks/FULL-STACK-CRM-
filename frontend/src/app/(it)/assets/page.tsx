export default function AssetsPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Asset Management</h1>
      <div className="bg-white rounded-lg shadow">
        <div className="p-6">
          <button className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700">
            Add Asset
          </button>
        </div>
        <div className="border-t">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Asset ID</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Type</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Assigned To</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="px-6 py-4 text-sm text-gray-900">AST001</td>
                <td className="px-6 py-4 text-sm text-gray-900">Dell Laptop</td>
                <td className="px-6 py-4 text-sm text-gray-900">Laptop</td>
                <td className="px-6 py-4 text-sm text-gray-900">John Doe</td>
                <td className="px-6 py-4 text-sm text-gray-900">Active</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}