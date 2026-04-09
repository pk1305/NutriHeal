import { useState } from "react";

function SymptomChecker() {
  const [input, setInput] = useState("");
  const [result, setResult] = useState<any>(null);

  const analyzeSymptoms = () => {
    const symptoms = input.toLowerCase();

    let analysis = {
      condition: "Unknown",
      severity: "Low",
      advice: "Monitor symptoms and consult a doctor if needed.",
    };

    // 🔥 MULTI-SYMPTOM LOGIC
    if (symptoms.includes("fever") && symptoms.includes("cough")) {
      analysis = {
        condition: "Flu or Viral Infection",
        severity: "Medium",
        advice: "Rest, hydration, and paracetamol recommended.",
      };
    } 
    else if (symptoms.includes("fever") && symptoms.includes("body pain")) {
      analysis = {
        condition: "Dengue or Viral Fever",
        severity: "High",
        advice: "Consult doctor immediately and get blood test.",
      };
    }
    else if (symptoms.includes("chest pain")) {
      analysis = {
        condition: "Possible Heart Issue",
        severity: "Critical",
        advice: "Seek emergency medical help immediately.",
      };
    }
    else if (symptoms.includes("headache") && symptoms.includes("nausea")) {
      analysis = {
        condition: "Migraine",
        severity: "Medium",
        advice: "Rest in a dark room, avoid stress.",
      };
    }
    else if (symptoms.includes("frequent urination") || symptoms.includes("high sugar")) {
      analysis = {
        condition: "Diabetes",
        severity: "High",
        advice: "Monitor sugar levels, maintain diet & exercise.",
      };
    }
    else if (symptoms.includes("fatigue") && symptoms.includes("weight loss")) {
      analysis = {
        condition: "Thyroid or Metabolic Issue",
        severity: "Medium",
        advice: "Get thyroid test done.",
      };
    }
    else if (symptoms.includes("anxiety") || symptoms.includes("stress")) {
      analysis = {
        condition: "Mental Health Concern",
        severity: "Medium",
        advice: "Practice meditation, consult therapist if needed.",
      };
    }

    setResult(analysis);
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-4">

      <h1 className="text-4xl font-bold mb-6 text-center">
        AI Symptom Checker
      </h1>

      <div className="w-full max-w-xl bg-white/10 backdrop-blur-lg p-6 rounded-xl shadow-lg">

        <textarea
          placeholder="Describe your symptoms (e.g. fever, cough, headache...)"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          className="w-full p-3 rounded-lg mb-4 text-black h-28"
        />

        <button
          onClick={analyzeSymptoms}
          className="w-full bg-blue-500 hover:bg-blue-600 p-3 rounded-lg font-semibold"
        >
          Analyze Symptoms
        </button>

        {result && (
          <div className="mt-6 p-4 bg-black/40 rounded-lg space-y-2">
            <h2 className="font-bold text-lg">Analysis Result</h2>

            <p><b>Condition:</b> {result.condition}</p>
            <p><b>Severity:</b> {result.severity}</p>
            <p><b>Advice:</b> {result.advice}</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default SymptomChecker;