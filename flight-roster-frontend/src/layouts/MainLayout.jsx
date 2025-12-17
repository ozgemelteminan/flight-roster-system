import React, { useState, useEffect } from 'react';
import { Outlet, Link, useLocation } from 'react-router-dom';
import { getCurrentToken, logout } from '../services/auth';
import logo from '../assets/image_931435.png'; 

export default function MainLayout() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const location = useLocation();

  useEffect(() => {
    const token = getCurrentToken();
    setIsLoggedIn(!!token);
  }, [location]);

  const handleLogout = () => {
    logout(); 
    window.location.href = '/'; 
  };

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col w-full">
      
      {/* --- NAVBAR --- */}
      <nav className="bg-blue-600 text-white shadow-xl w-full relative z-50">
        <div className="w-full max-w-[1920px] mx-auto px-8 py-3 flex justify-between items-center">
          
          {/* --- LOGO VE MARKA ADI --- */}
          {/* gap-3 yapılarak logo ve yazı birbirine yaklaştırıldı */}
          <Link to="/" className="flex items-center gap-1 group">
            
            {/* LOGO Kapsayıcısı: Görünen alan (Çerçeve) */}
            {/* h-14: Yüksekliği artırdık. items-start: Resmi yukarı sabitleyip altını kesiyoruz */}
            <div className="h-14 w-auto overflow-hidden flex items-start">
                <img 
                src={logo} 
                alt="T12 Logo" 
                // Resim boyutu h-24 (yaklaşık 96px) yapıldı -> Bu sayede enlemesine de büyüdü.
                // object-cover/contain yerine direkt boyut vererek genişlemesini sağladık.
                className="h-24 w-auto max-w-none drop-shadow-xl transition-transform duration-300 group-hover:scale-105" 
                />
            </div>
            
            {/* MARKA ADI */}
            <span className="text-3xl font-extrabold tracking-wider text-white drop-shadow-md group-hover:text-blue-100 transition-colors">
              T12 Flight Base
            </span>
          </Link>

          <div className="flex items-center space-x-6">
            <Link 
              to="/" 
              className="bg-blue-700 border border-blue-400 text-white px-10 py-2.5 rounded-lg font-semibold hover:bg-blue-500 transition shadow-sm"
            >
              Flights
            </Link>

            {isLoggedIn ? (
              <button 
                onClick={handleLogout}
                className="bg-red-500 text-white px-10 py-2.5 rounded-full font-bold hover:bg-red-600 transition shadow-md border border-red-400"
              >
                Sign Out
              </button>
            ) : (
              <Link 
                to="/login" 
                className="bg-white text-blue-600 px-10 py-2.5 rounded-full font-bold hover:bg-gray-100 transition shadow-md"
              >
                Sign In
              </Link>
            )}
          </div>
        </div>
      </nav>

      {/* --- SAYFA İÇERİĞİ --- */}
      <main className="flex-grow w-full max-w-[1920px] mx-auto px-6 py-8">
        <Outlet />
      </main>

      {/* --- FOOTER --- */}
      <footer className="bg-gray-800 text-gray-400 py-8 text-center w-full mt-auto">
        <p>&copy; 2025 Flight Roster System - CMPE331</p>
      </footer>
    </div>
  );
}