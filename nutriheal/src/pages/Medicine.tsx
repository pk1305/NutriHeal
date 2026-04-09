import { useState } from "react";

function Medicine() {
  const [medicine, setMedicine] = useState("");

  const dummyPrices = [
    { store: "Apollo Pharmacy", price: 120 },
    { store: "MedPlus", price: 110 },
    { store: "Local Store", price: 95 },
  ];

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4">
      <h1 className="text-4xl font-bold mb-6">Medicine Finder</h1>

      <div className="bg-white/10 p-6 rounded-xl w-full max-w-md">

        <input
          placeholder="Enter medicine name"
          value={medicine}
          onChange={(e) => setMedicine(e.target.value)}
          className="w-full p-3 mb-4 rounded text-black"
        />

        <button className="w-full bg-purple-500 p-3 rounded mb-4">
          Compare Prices
        </button>

        {medicine && (
          <div className="space-y-2">
            {dummyPrices.map((item, i) => (
              <div key={i} className="flex justify-between bg-black/40 p-2 rounded">
                <span>{item.store}</span>
                <span>₹{item.price}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default Medicine;