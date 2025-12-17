import { BrowserRouter, Routes, Route } from 'react-router-dom';
import MainLayout from './layouts/MainLayout'; // Layout'u import et
import LoginPage from './pages/LoginPage';
import FlightSearchPage from './pages/FlightSearchPage';
import RosterPage from './pages/RosterPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        
        {/* Layout içindeki sayfalar */}
        <Route element={<MainLayout />}>
          <Route path="/" element={<FlightSearchPage />} />
          <Route path="/roster/:flightNumber" element={<RosterPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;