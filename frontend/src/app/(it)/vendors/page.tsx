export default function VendorsPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Vendor Management</h1>
      <div className="bg-white rounded-lg shadow">
        <div className="p-6">
          <button className="bg-purple-600 text-white px-4 py-2 rounded-md hover:bg-purple-700">
            Add Vendor
          </button>
        </div>
        <div className="border-t">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Vendor ID</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Contact</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Category</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="px-6 py-4 text-sm text-gray-900">VEN001</td>
                <td className="px-6 py-4 text-sm text-gray-900">Tech Solutions Inc</td>
                <td className="px-6 py-4 text-sm text-gray-900">contact@techsolutions.com</td>
                <td className="px-6 py-4 text-sm text-gray-900">IT Services</td>
                <td className="px-6 py-4 text-sm text-gray-900">Active</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}