export default function VendorForm() {
  return (
    <form className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700">Vendor Name</label>
        <input type="text" className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700">Contact Email</label>
        <input type="email" className="mt-1 block w-full border border-gray-300 rounded-md px-3 py-2" />
      </div>
      <button type="submit" className="bg-purple-600 text-white px-4 py-2 rounded-md hover:bg-purple-700">
        Add Vendor
      </button>
    </form>
  )
}