import { Routes, Route } from "react-router-dom";
import Index from "./pages/Index";
import SymptomChecker from "./pages/SymptomChecker";
import Reports from "./pages/Reports";
import Nutrition from "./pages/Nutrition";
import Medicine from "./pages/Medicine";
import Emergency from "./pages/Emergency";
import Navbar from "./components/Navbar";

function App() {
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/" element={<Index />} />
        <Route path="/symptom-checker" element={<SymptomChecker />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/nutrition" element={<Nutrition />} />
        <Route path="/medicine" element={<Medicine />} />
        <Route path="/emergency" element={<Emergency />} />
      </Routes>
    </>
  );
}

export default App;