export default function RoutingPage() {
  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">Ticket Routing Rules</h1>
      <div className="bg-white rounded-lg shadow p-6">
        <div className="space-y-4">
          <div className="border border-gray-200 rounded-lg p-4">
            <h3 className="font-semibold">IT Tickets</h3>
            <p className="text-sm text-gray-600">Route to IT Department based on category</p>
            <div className="mt-2">
              <span className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">Hardware</span>
              <span className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded ml-1">Software</span>
            </div>
          </div>
          <div className="border border-gray-200 rounded-lg p-4">
            <h3 className="font-semibold">HR Tickets</h3>
            <p className="text-sm text-gray-600">Route to HR Department based on type</p>
            <div className="mt-2">
              <span className="inline-block bg-green-100 text-green-800 text-xs px-2 py-1 rounded">Leave</span>
              <span className="inline-block bg-green-100 text-green-800 text-xs px-2 py-1 rounded ml-1">Benefits</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}