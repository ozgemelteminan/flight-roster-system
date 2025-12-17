import React, { useEffect, useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { getFlights } from '../services/api';
import { getCurrentToken } from '../services/auth';

export default function FlightSearchPage() {
  const [flights, setFlights] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  const [searchParams, setSearchParams] = useState({
    from: '',
    to: '',
    date: ''
  });

  const [passengers, setPassengers] = useState({
    adult: 1,
    child: 0,
    infant: 0
  });
  
  const [isPassengerMenuOpen, setIsPassengerMenuOpen] = useState(false);
  const passengerMenuRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    function handleClickOutside(event) {
      if (passengerMenuRef.current && !passengerMenuRef.current.contains(event.target)) {
        setIsPassengerMenuOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, [passengerMenuRef]);

  useEffect(() => {
    fetchFlights();
  }, []);

  const fetchFlights = async (filters = {}) => {
    try {
      setLoading(true);
      setError(null);
      const data = await getFlights(filters);
      setFlights(data);
    } catch (err) {
      console.error("Uçuşlar çekilemedi:", err);
      setError("Uçuş listesi yüklenemedi.");
    } finally {
      setLoading(false);
    }
  };

  const handleInputChange = (e) => {
    setSearchParams({
      ...searchParams,
      [e.target.name]: e.target.value
    });
  };

  // --- YOLCU SAYISI GÜNCELLEME (GÜNCELLENMİŞ MANTIK) ---
  const handlePassengerChange = (type, operation) => {
    setPassengers(prev => {
      const totalSeats = prev.adult + prev.child;
      const currentValue = prev[type];

      if (operation === 'increment') {
        // 1. Kural: Toplam koltuk (Yetişkin + Çocuk) 10'u geçemez
        if ((type === 'adult' || type === 'child') && totalSeats >= 10) {
          return prev;
        }
        
        // 2. Kural: Bebek sayısı Yetişkin sayısını geçemez
        // (Her bebek için bir kucak/yetişkin lazım)
        if (type === 'infant' && prev.infant >= prev.adult) {
          return prev;
        }

        return { ...prev, [type]: currentValue + 1 };
      } 
      
      if (operation === 'decrement') {
        if (currentValue <= 0) return prev;
        
        // En az 1 yetişkin olmak zorunda
        if (type === 'adult' && currentValue <= 1) return prev;

        let newState = { ...prev, [type]: currentValue - 1 };

        // 3. Kural: Yetişkin sayısı azalırsa ve bebek sayısının altına düşerse, bebek sayısını da indir
        // (Örn: 2 Yetişkin 2 Bebek varken Yetişkin 1'e düşerse Bebek de 1 olmalı)
        if (type === 'adult' && newState.adult < newState.infant) {
          newState.infant = newState.adult;
        }

        return newState;
      }
      
      return prev;
    });
  };

  const handleSearch = () => {
    fetchFlights(searchParams);
  };

  const handleSelectFlight = (flightNumber) => {
    const token = getCurrentToken();
    if (token) {
      // Toplam koltuk ihtiyacı (Yetişkin + Çocuk)
      const totalSeatsNeeded = passengers.adult + passengers.child;
      
      // Navigate ile veriyi 'state' olarak gönderiyoruz
      navigate(`/roster/${flightNumber}`, { 
        state: { totalPassengers: totalSeatsNeeded } 
      });
    } else {
      navigate('/login');
    }
  };

  const getPassengerSummary = () => {
    const parts = [];
    if (passengers.adult > 0) parts.push(`${passengers.adult} Adult`);
    if (passengers.child > 0) parts.push(`${passengers.child} Child`);
    if (passengers.infant > 0) parts.push(`${passengers.infant} Infant`);
    return parts.join(', ');
  };

  return (
    <div>
      {/* --- ARAMA BARI --- */}
      <div className="bg-white p-4 rounded-xl shadow-md mb-8">
        <div className="grid grid-cols-1 md:grid-cols-5 gap-3 items-center">
           
           {/* FROM */}
           <div className="relative">
             <label className="text-xs font-bold text-gray-500 ml-1 uppercase">From</label>
             <input type="text" name="from" value={searchParams.from} onChange={handleInputChange} placeholder="City or Code" className="border border-gray-300 p-3 rounded-lg w-full focus:ring-2 focus:ring-blue-500 outline-none font-semibold text-gray-700" />
           </div>
           
           {/* TO */}
           <div className="relative">
             <label className="text-xs font-bold text-gray-500 ml-1 uppercase">To</label>
             <input type="text" name="to" value={searchParams.to} onChange={handleInputChange} placeholder="City or Code" className="border border-gray-300 p-3 rounded-lg w-full focus:ring-2 focus:ring-blue-500 outline-none font-semibold text-gray-700" />
           </div>
           
           {/* DATE */}
           <div className="relative">
             <label className="text-xs font-bold text-gray-500 ml-1 uppercase">Date</label>
             <input type="date" name="date" value={searchParams.date} onChange={handleInputChange} className="border border-gray-300 p-3 rounded-lg w-full focus:ring-2 focus:ring-blue-500 outline-none font-semibold text-gray-700" />
           </div>

           {/* --- PASSENGERS --- */}
           <div className="relative" ref={passengerMenuRef}>
             <label className="text-xs font-bold text-gray-500 ml-1 uppercase">Passengers</label>
             <button 
               onClick={() => setIsPassengerMenuOpen(!isPassengerMenuOpen)}
               className="border border-gray-300 p-3 rounded-lg w-full text-left bg-white focus:ring-2 focus:ring-blue-500 outline-none font-semibold text-gray-700 flex justify-between items-center truncate"
             >
               <span className="truncate text-sm">{getPassengerSummary()}</span>
               <svg className="w-4 h-4 text-gray-500 flex-shrink-0 ml-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7"></path></svg>
             </button>

             {/* Dropdown Menüsü */}
             {isPassengerMenuOpen && (
               <div className="absolute top-full left-0 mt-2 w-72 bg-white border border-gray-200 rounded-xl shadow-xl z-50 p-4 animate-fade-in-up">
                 
                 {/* 1. Yetişkin Satırı */}
                 <div className="flex justify-between items-center mb-4">
                   <div>
                     <p className="font-bold text-gray-800">Adults</p>
                     <p className="text-xs text-gray-500">Age 12+</p>
                   </div>
                   <div className="flex items-center space-x-3">
                     <button onClick={() => handlePassengerChange('adult', 'decrement')} className="w-8 h-8 rounded-full bg-gray-100 hover:bg-gray-200 text-gray-600 font-bold flex items-center justify-center transition">-</button>
                     <span className="font-bold w-4 text-center">{passengers.adult}</span>
                     {/* Toplam koltuk 10 olunca + butonu pasif olur */}
                     <button onClick={() => handlePassengerChange('adult', 'increment')} className={`w-8 h-8 rounded-full font-bold flex items-center justify-center transition ${passengers.adult + passengers.child >= 10 ? 'bg-gray-100 text-gray-400 cursor-not-allowed' : 'bg-blue-100 hover:bg-blue-200 text-blue-600'}`}>+</button>
                   </div>
                 </div>

                 {/* 2. Çocuk Satırı */}
                 <div className="flex justify-between items-center mb-4">
                   <div>
                     <p className="font-bold text-gray-800">Children</p>
                     <p className="text-xs text-gray-500">Age 2-12</p>
                   </div>
                   <div className="flex items-center space-x-3">
                     <button onClick={() => handlePassengerChange('child', 'decrement')} className="w-8 h-8 rounded-full bg-gray-100 hover:bg-gray-200 text-gray-600 font-bold flex items-center justify-center transition">-</button>
                     <span className="font-bold w-4 text-center">{passengers.child}</span>
                     <button onClick={() => handlePassengerChange('child', 'increment')} className={`w-8 h-8 rounded-full font-bold flex items-center justify-center transition ${passengers.adult + passengers.child >= 10 ? 'bg-gray-100 text-gray-400 cursor-not-allowed' : 'bg-blue-100 hover:bg-blue-200 text-blue-600'}`}>+</button>
                   </div>
                 </div>

                 {/* 3. Bebek Satırı (GÜNCELLENDİ) */}
                 <div className="flex justify-between items-center">
                   <div>
                     <p className="font-bold text-gray-800">Infants</p>
                     <p className="text-xs text-gray-500">Age 0-2 (Lap)</p>
                   </div>
                   <div className="flex items-center space-x-3">
                     <button onClick={() => handlePassengerChange('infant', 'decrement')} className="w-8 h-8 rounded-full bg-gray-100 hover:bg-gray-200 text-gray-600 font-bold flex items-center justify-center transition">-</button>
                     <span className="font-bold w-4 text-center">{passengers.infant}</span>
                     
                     {/* Bebek sayısı yetişkin sayısına eşitlenince + butonu pasif olur */}
                     <button 
                       onClick={() => handlePassengerChange('infant', 'increment')} 
                       className={`w-8 h-8 rounded-full font-bold flex items-center justify-center transition ${passengers.infant >= passengers.adult ? 'bg-gray-100 text-gray-400 cursor-not-allowed' : 'bg-blue-100 hover:bg-blue-200 text-blue-600'}`}
                     >
                       +
                     </button>
                   </div>
                 </div>

                 {/* Bilgilendirme Mesajları */}
                 <div className="mt-3 text-center">
                    {passengers.adult + passengers.child >= 10 && (
                        <p className="text-xs text-red-500 font-medium">Maximum 10 seats can be selected.</p>
                    )}
                    {passengers.infant >= passengers.adult && passengers.adult + passengers.child < 10 && (
                        <p className="text-xs text-orange-500 font-medium">It is necessary for each infant to have an adult.</p>
                    )}
                 </div>

               </div>
             )}
           </div>
           
           {/* SEARCH BUTTON */}
           <div className="relative">
             <label className="text-xs font-bold text-transparent ml-1">Search</label>
             <button onClick={handleSearch} className="bg-blue-600 text-white font-bold py-3 rounded-lg w-full hover:bg-blue-700 transition shadow-md active:scale-95">
               Search
             </button>
           </div>

        </div>
      </div>

      {/* --- UÇUŞ LİSTESİ --- */}
      <h2 className="text-xl font-bold mb-4 text-gray-700 px-1">
        {flights.length > 0 ? 'Available Flights' : 'No Flights Found'}
      </h2>
      
      {loading && (
        <div className="flex justify-center py-10">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-600"></div>
        </div>
      )}
      
      {error && <div className="bg-red-50 text-red-600 p-4 rounded mb-4 border border-red-200">{error}</div>}

      <div className="space-y-4">
        {!loading && !error && flights.map((flight) => (
          <div key={flight.flight_number} className="bg-white border border-gray-200 p-6 rounded-lg shadow-sm hover:shadow-md transition flex justify-between items-center group">
            
            <div className="flex flex-col justify-center">
              <div className="flex items-center flex-wrap gap-2 mb-2">
                <span className="text-2xl font-bold text-blue-900 group-hover:text-blue-700 transition-colors">
                  {flight.source_airport?.code || flight.source} ➔ {flight.destination_airport?.code || flight.destination}
                </span>
                <span className="hidden sm:inline-block text-gray-300">|</span>
                <span className="text-sm font-medium text-gray-500 bg-gray-100 px-2 py-1 rounded">
                  {flight.flight_number} • {flight.vehicle_type?.type_name || flight.vehicle}
                </span>
              </div>
              
              <div className="flex items-center text-gray-600">
                <svg className="w-4 h-4 mr-1 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                <span className="text-lg font-bold text-gray-800 mr-3">
                  {flight.departure_time 
                    ? new Date(flight.departure_time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) 
                    : '--:--'}
                </span>
                <span className="text-sm border-l pl-3 border-gray-300">
                   {flight.departure_time 
                    ? new Date(flight.departure_time).toLocaleDateString() 
                    : ''}
                </span>
              </div>
            </div>

            <div className="text-right pl-4">
               <button 
                 onClick={() => handleSelectFlight(flight.flight_number)}
                 className="inline-block bg-blue-600 text-white font-semibold px-6 py-3 rounded-lg hover:bg-blue-700 transition shadow-md active:scale-95 whitespace-nowrap"
               >
                 Select Flight &gt;
               </button>
            </div>
          </div>
        ))}

        {!loading && !error && flights.length === 0 && (
            <div className="text-center py-10 bg-gray-50 rounded-lg border border-dashed border-gray-300">
              <p className="text-gray-500 italic">Aradığınız kriterlere uygun uçuş bulunamadı.</p>
              <button onClick={() => { setSearchParams({ from: '', to: '', date: '' }); fetchFlights(); }} className="text-blue-600 underline mt-2 text-sm hover:text-blue-800">
                Tüm uçuşları göster
              </button>
            </div>
        )}
      </div>
    </div>
  );
}