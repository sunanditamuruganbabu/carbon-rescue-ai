import { Routes, Route } from "react-router-dom";
import NavBar from "./components/NavBar";
import Calculator from "./pages/Calculator";
import Simulator from "./pages/Simulator";
import Coach from "./pages/Coach";
import History from "./pages/History";

export default function App() {
  return (
    <div className="min-h-screen bg-paper text-ink">
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:rounded-sm focus:bg-ink focus:px-4 focus:py-2 focus:text-paper"
      >
        Skip to main content
      </a>
      <NavBar />
      <main id="main-content" className="mx-auto max-w-4xl px-6 py-12">
        <Routes>
          <Route path="/" element={<Calculator />} />
          <Route path="/simulator" element={<Simulator />} />
          <Route path="/coach" element={<Coach />} />
          <Route path="/history" element={<History />} />
        </Routes>
      </main>
    </div>
  );
}
