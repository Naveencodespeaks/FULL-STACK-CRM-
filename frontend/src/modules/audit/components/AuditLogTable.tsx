export default function AuditLogTable() {
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Timestamp</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">User</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Action</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Resource</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Details</th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          <tr>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">2024-01-01 10:30:00</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">admin@example.com</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">CREATE</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">User</td>
            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">Created new user</td>
          </tr>
        </tbody>
      </table>
    </div>
  )
}