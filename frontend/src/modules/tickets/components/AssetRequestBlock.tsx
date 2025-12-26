export default function AssetRequestBlock() {
  return (
    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
      <h4 className="font-semibold text-blue-900 mb-2">Asset Request</h4>
      <p className="text-blue-800 mb-3">This ticket includes a request for the following assets:</p>
      <ul className="list-disc list-inside text-blue-700 space-y-1">
        <li>Dell Laptop - Model XPS 13</li>
        <li>Wireless Mouse</li>
        <li>USB-C Adapter</li>
      </ul>
      <div className="mt-3 flex space-x-2">
        <button className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700">
          Approve
        </button>
        <button className="bg-red-600 text-white px-3 py-1 rounded text-sm hover:bg-red-700">
          Reject
        </button>
      </div>
    </div>
  )
}