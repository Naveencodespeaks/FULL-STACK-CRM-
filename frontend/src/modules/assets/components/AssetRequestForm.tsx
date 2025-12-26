export default function AssetRequestForm() {
  return (
    <form className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700">Asset Type</label>
        <select className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2">
          <option>Laptop</option>
          <option>Desktop</option>
          <option>Monitor</option>
          <option>Phone</option>
        </select>
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700">Justification</label>
        <textarea rows={3} className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2"></textarea>
      </div>
      <button type="submit" className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700">
        Request Asset
      </button>
    </form>
  )
}