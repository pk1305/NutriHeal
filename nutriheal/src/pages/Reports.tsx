import { useState } from "react";

function Reports() {
  const [file, setFile] = useState<File | null>(null);

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4">
      <h1 className="text-4xl font-bold mb-6">Health Report Upload</h1>

      <div className="bg-white/10 backdrop-blur-lg p-6 rounded-xl w-full max-w-md">
        
        <input
          type="file"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="mb-4"
        />

        {file && (
          <p className="text-sm mb-4">Selected: {file.name}</p>
        )}

        <button className="w-full bg-green-500 p-3 rounded-lg">
          Analyze Report
        </button>

        <div className="mt-4 text-sm text-gray-300">
          (AI analysis can be added later)
        </div>
      </div>
    </div>
  );
}

export default Reports;