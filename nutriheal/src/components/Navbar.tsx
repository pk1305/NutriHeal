import { Link } from "react-router-dom";

function Navbar() {
  return (
    <div className="fixed top-0 w-full bg-black/30 backdrop-blur-md z-50">
      <div className="max-w-6xl mx-auto flex justify-between p-4 text-white">
        
        <h1 className="font-bold">NutriHeal</h1>

        <div className="flex gap-6 text-sm">
          <Link to="/">Home</Link>
          <Link to="/symptom-checker">Symptoms</Link>
          <Link to="/reports">Reports</Link>
          <Link to="/nutrition">Nutrition</Link>
          <Link to="/medicine">Medicine</Link>
          <Link to="/emergency">Emergency</Link>
        </div>
      </div>
    </div>
  );
}

export default Navbar;