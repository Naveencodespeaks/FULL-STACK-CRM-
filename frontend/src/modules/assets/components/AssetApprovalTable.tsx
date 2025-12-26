export default function AssetApprovalTable() {
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Request ID</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Employee</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Asset Type</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          <tr>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">#AR001</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">John Doe</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">Laptop</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">Pending</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
              <button className="text-green-600 hover:text-green-900 mr-2">Approve</button>
              <button className="text-red-600 hover:text-red-900">Reject</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  )
}