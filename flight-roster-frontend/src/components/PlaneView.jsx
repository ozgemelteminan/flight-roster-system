import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function PlaneView({ data, totalPassengers = 1, isAdmin = false }) {
  const navigate = useNavigate();
  
  if (!data) return null;

  const { seat_plan_json, seat_map, vehicle_type_name, flight_number } = data;
  const [selectedSeats, setSelectedSeats] = useState([]);

  // 1. JSON Parse
  let plan = seat_plan_json;
  if (typeof plan === 'string') {
    try {
      plan = JSON.parse(plan);
      if (typeof plan === 'string') plan = JSON.parse(plan);
    } catch (e) {
      plan = {};
    }
  }

  // 2. Satır ve Özel Alan Bilgileri
  const totalRows = plan?.rows || 0;
  const rows = Array.from({ length: totalRows }, (_, i) => i + 1);
  const businessRowNumbers = plan?.business_rows || [];
  const exitRowNumbers = plan?.special_rows?.exit_rows || [];

  // 3. Koltuk Haritası
  const seatOccupants = {};
  if (seat_map && Array.isArray(seat_map)) {
    seat_map.forEach(person => {
      seatOccupants[person.seat_number] = person;
    });
  }

  // Olay Yönetimi
  const handleSeatClick = (seatId, isOccupied) => {
    if (isOccupied) return; 
    if (selectedSeats.includes(seatId)) {
      setSelectedSeats(prev => prev.filter(id => id !== seatId));
    } else {
      if (selectedSeats.length < totalPassengers) {
        setSelectedSeats(prev => [...prev, seatId]);
      } else {
        alert(`You can select a maximum of ${totalPassengers} seats.`);
      }
    }
  };

  const calculateTotalPrice = () => {
    return selectedSeats.reduce((total, seatId) => {
      const rowNum = parseInt(seatId);
      const isBusiness = businessRowNumbers.includes(rowNum);
      const price = isBusiness ? 20000 : 5000;
      return total + price;
    }, 0);
  };

  const handlePurchase = () => {
    if (selectedSeats.length !== totalPassengers) {
      alert(`Please select ${totalPassengers} seats.`);
      return;
    }
    alert("Transaction Successful! Have a nice flight.");
    navigate('/');
  };

  return (
    <div className="flex flex-col items-center justify-center py-10 bg-gray-50 min-h-screen overflow-hidden">
      
      {/* BAŞLIK */}
      <div className="text-center mb-16 relative z-20">
        <h2 className="text-3xl font-bold text-gray-800 tracking-tight">
          {vehicle_type_name || "Aircraft"} Seat Map
        </h2>
        <div className="flex items-center justify-center gap-3 mt-2 text-gray-500">
          <span className="font-semibold text-blue-600 bg-blue-50 px-3 py-1 rounded-full text-sm">
            {flight_number}
          </span>
          <span className="text-sm">
            Select <strong className="text-gray-800">{totalPassengers}</strong> seat(s)
          </span>
        </div>
      </div>
      
      {/* --- UÇAK GÖVDESİ, KANATLAR VE KUYRUK --- */}
      <div className="relative mb-20">
        
        {/* SOL KANAT (Genişletilmiş ve Açılı) */}
        <div className="absolute top-[30%] -left-64 w-72 h-40 bg-gray-200 border-[4px] border-gray-300 rounded-l-[40%] transform -skew-x-12 rotate-[-15deg] z-0 shadow-lg"></div>

        {/* SAĞ KANAT (Genişletilmiş ve Açılı) */}
        <div className="absolute top-[30%] -right-64 w-72 h-40 bg-gray-200 border-[4px] border-gray-300 rounded-r-[40%] transform skew-x-12 rotate-[15deg] z-0 shadow-lg"></div>

        {/* ANA GÖVDE (Kanatların Önünde, z-10) */}
        <div className="relative z-10 bg-white px-16 py-16 rounded-t-[100px] rounded-b-[160px] border-[8px] border-gray-200 shadow-2xl inline-block">
          
          {/* Koltuklar Container */}
          <div className="relative flex flex-col gap-3">
            {rows.length > 0 ? (
              rows.map(rowNum => {
                const isBusiness = businessRowNumbers.includes(rowNum);
                const isExitRow = exitRowNumbers.includes(rowNum);
                
                let leftSide = isBusiness ? ['A', 'B'] : ['A', 'B', 'C'];
                let rightSide = isBusiness ? ['C', 'D'] : ['D', 'E', 'F'];

                return (
                  <div key={rowNum} className="relative">
                    
                    {/* EXIT ROW İŞARETLERİ */}
                    {isExitRow && (
                      <>
                        <div className="absolute -left-14 top-1/2 -translate-y-1/2 flex flex-col items-center">
                          <span className="text-[10px] font-bold text-red-500 tracking-widest -rotate-90">EXIT</span>
                          <svg className="w-5 h-5 text-red-500 -rotate-90" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 5l7 7-7 7M5 5l7 7-7 7"></path></svg>
                        </div>
                        <div className="absolute -right-14 top-1/2 -translate-y-1/2 flex flex-col items-center">
                          <span className="text-[10px] font-bold text-red-500 tracking-widest rotate-90">EXIT</span>
                          <svg className="w-5 h-5 text-red-500 rotate-90" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 5l7 7-7 7M5 5l7 7-7 7"></path></svg>
                        </div>
                      </>
                    )}

                    {/* SATIR YAPISI */}
                    <div className={`flex items-center justify-between transition-all ${isBusiness ? 'mb-6 px-4 gap-16' : 'gap-10'} ${isExitRow ? 'py-4' : ''}`}>
                      
                      {/* SOL Taraf */}
                      <div className={`flex ${isBusiness ? 'gap-6' : 'gap-3'}`}>
                        {leftSide.map(col => 
                          <Seat 
                            key={`${rowNum}${col}`} 
                            row={rowNum} col={col} 
                            occupants={seatOccupants} isBusiness={isBusiness} 
                            selectedSeats={selectedSeats} onSeatClick={handleSeatClick} 
                            isAdmin={isAdmin}
                          />
                        )}
                      </div>

                      {/* Koridor Numarası */}
                      <span className={`font-mono font-bold text-xl w-8 text-center select-none ${isExitRow ? 'text-red-400' : 'text-gray-300'}`}>
                        {rowNum}
                      </span>

                      {/* SAĞ Taraf */}
                      <div className={`flex ${isBusiness ? 'gap-6' : 'gap-3'}`}>
                        {rightSide.map(col => 
                          <Seat 
                            key={`${rowNum}${col}`} 
                            row={rowNum} col={col} 
                            occupants={seatOccupants} isBusiness={isBusiness} 
                            selectedSeats={selectedSeats} onSeatClick={handleSeatClick} 
                            isAdmin={isAdmin}
                          />
                        )}
                      </div>
                    </div>
                  </div>
                );
              })
            ) : (
              <div className="text-red-500 font-bold p-6">Seat plan data not found.</div>
            )}
          </div>
        </div>
      </div>
      
      {/* LEJANT (Sabit Alt Bar Yerine Normal Akışta) */}
      <div className="flex flex-wrap justify-center gap-8 p-6 bg-white rounded-2xl border border-gray-100 shadow-lg w-full max-w-3xl relative z-10">
        <LegendItem color="bg-yellow-400" label="Selected" />
        <LegendItem color="bg-blue-600" label="Economy (Occupied)" />
        <LegendItem color="bg-red-600" label="Business (Occupied)" />
        <LegendItem color="bg-gray-100 border-gray-300" label="Available" isBox />
      </div>

      {/* SATIN ALMA BUTONU */}
      {selectedSeats.length > 0 && (
        <div className="fixed bottom-10 right-10 z-50 animate-bounce-in">
          <button 
            onClick={handlePurchase}
            className={`
              group shadow-2xl rounded-2xl py-4 px-8 flex items-center gap-6 transition-all transform hover:scale-105 active:scale-95 border-2
              ${selectedSeats.length === totalPassengers 
                ? 'bg-gray-900 text-white border-gray-700 hover:bg-black' 
                : 'bg-gray-100 text-gray-400 border-gray-300 cursor-not-allowed'
              }
            `}
          >
            <div className="text-right border-r border-gray-500 pr-6">
              <p className="text-[10px] font-bold uppercase tracking-widest opacity-70">Total</p>
              <p className="text-2xl font-black font-mono">
                {calculateTotalPrice().toLocaleString('en-US')} ₺
              </p>
            </div>
            
            <div className="flex items-center gap-3">
              <span className="text-lg font-bold">
                {selectedSeats.length === totalPassengers ? "Confirm" : `${selectedSeats.length}/${totalPassengers} Seats`}
              </span>
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="3" d="M5 12h14m-7-7l7 7-7 7"></path></svg>
            </div>
          </button>
        </div>
      )}
    </div>
  );
}

const LegendItem = ({ color, label, isBox }) => (
  <div className="flex items-center gap-3">
    <div className={`w-6 h-6 rounded-md shadow-sm ${color} ${isBox ? 'border-2' : ''}`}></div>
    <span className="text-sm font-semibold text-gray-600">{label}</span>
  </div>
);

function Seat({ row, col, occupants, isBusiness, selectedSeats, onSeatClick, isAdmin }) {
  const seatId = `${row}${col}`;
  const occupant = occupants[seatId];
  const isSelected = selectedSeats.includes(seatId); 
  
  let bgClass = "bg-gray-100 hover:bg-gray-200";
  let borderClass = "border-gray-300";
  let textClass = "text-gray-400";
  let cursorClass = "cursor-pointer";
  let shadowClass = "shadow-sm";

  if (occupant) {
    cursorClass = "cursor-not-allowed opacity-90"; 
    textClass = "text-white/90";
    
    if (occupant.person_type === 'Passenger') {
       if (isBusiness) {
         bgClass = "bg-red-600"; 
         borderClass = "border-red-700";
       } else {
         bgClass = "bg-blue-600"; 
         borderClass = "border-blue-700";
       }
    }
    else if (occupant.person_type && occupant.person_type.includes('Crew')) {
        bgClass = "bg-purple-500";
        borderClass = "border-purple-600";
    }
  } 
  else if (isSelected) {
    bgClass = "bg-yellow-400";
    borderClass = "border-yellow-600";
    textClass = "text-yellow-900";
    shadowClass = "shadow-md ring-2 ring-yellow-200";
  }

  const sizeClass = isBusiness 
    ? "w-16 h-14 rounded-2xl text-lg border-b-[6px]" 
    : "w-11 h-11 rounded-xl text-sm border-b-[4px]";

  return (
    <div className="relative group flex flex-col items-center">
      <div 
        onClick={() => onSeatClick(seatId, !!occupant)}
        className={`
          relative flex items-center justify-center font-black 
          transition-all duration-200 transform active:scale-95
          ${sizeClass} ${bgClass} ${borderClass} ${textClass} ${cursorClass} ${shadowClass}
        `}
      >
        <span className="z-10">{col}</span>

        {/* --- İNDİKATÖRLER (Daha Canlı Renkler) --- */}
        {!isSelected && !occupant && (
            <div className={`absolute bottom-0 left-0 w-full h-1.5 rounded-b-lg opacity-60 ${isBusiness ? 'bg-red-600' : 'bg-blue-600'}`}></div>
        )}
      </div>
      
      {occupant && (
        <div className="absolute bottom-full mb-3 hidden group-hover:block w-auto min-w-[120px] bg-gray-900 text-white text-xs p-3 rounded-xl z-50 text-center shadow-2xl animate-fade-in-up">
          <p className="font-bold text-sm mb-1 text-gray-100">
            {isAdmin ? occupant.name : "Occupied"}
          </p>
          <div className="w-full h-px bg-gray-700 my-1"></div>
          <div className="flex justify-between gap-4 text-gray-400 text-[10px] uppercase font-semibold">
             <span>{isAdmin ? occupant.person_type : "Seat"}</span>
             <span className="text-white">{occupant.seat_number}</span>
          </div>
        </div>
      )}
    </div>
  );
}