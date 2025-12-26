export default function TicketDetails() {
  return (
    <div className="bg-white rounded-lg shadow p-6">
      <div className="border-b pb-4 mb-4">
        <h1 className="text-2xl font-bold">#001 - Laptop Issue</h1>
        <div className="flex items-center space-x-4 mt-2">
          <span className="bg-yellow-100 text-yellow-800 text-sm px-2 py-1 rounded">Open</span>
          <span className="text-gray-600">Created: 2024-01-01</span>
          <span className="text-gray-600">Assigned to: IT Team</span>
        </div>
      </div>
      <div>
        <h3 className="font-semibold mb-2">Description</h3>
        <p className="text-gray-700">My laptop is not starting up properly. The screen remains black after pressing the power button.</p>
      </div>
    </div>
  )
}