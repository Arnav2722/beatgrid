import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { SessionProvider } from './context/SessionContext';
import { Nav } from './components/ui/Nav';
import Landing from './pages/Landing';
import Studio from './pages/Studio';
import Analysis from './pages/Analysis';
import MixStudio from './pages/MixStudio';
import Player from './pages/Player';

function App() {
  return (
    <SessionProvider>
      <BrowserRouter>
        <div className="min-h-screen bg-[#0a0a0f] text-white">
          <Nav />
          <main className="pt-16">
            <Routes>
              <Route path="/" element={<Landing />} />
              <Route path="/studio" element={<Studio />} />
              <Route path="/analysis" element={<Analysis />} />
              <Route path="/mix" element={<MixStudio />} />
              <Route path="/player" element={<Player />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </SessionProvider>
  );
}

export default App;
