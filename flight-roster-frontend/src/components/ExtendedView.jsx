import React, { useState, useEffect } from 'react';
import { getAllPilots, getAllCabinCrew, replaceCrewMember, getUserInfo } from '../services/api';

export default function ExtendedView({ data }) {
  const [isAdmin, setIsAdmin] = useState(false);
  
  // Modal State'leri
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedRole, setSelectedRole] = useState(null);
  const [personToReplace, setPersonToReplace] = useState(null);
  const [availableStaff, setAvailableStaff] = useState([]);
  const [newSelectedId, setNewSelectedId] = useState('');

  useEffect(() => {
    getUserInfo().then(info => setIsAdmin(info.is_superuser)).catch(() => setIsAdmin(false));
  }, []);

  if (!data) return <div className="p-6 text-center text-gray-500">Veri yok.</div>;

  // Verileri parçala
  const { flight_crew, cabin_crew, passengers, flight_number } = data; 

  const handleOpenModal = async (person, role) => {
    setPersonToReplace(person);
    setSelectedRole(role);
    setNewSelectedId(''); 
    setIsModalOpen(true);

    try {
      let staffList = [];
      if (role === 'pilot') {
        staffList = await getAllPilots();
      } else if (role === 'cabin') {
        staffList = await getAllCabinCrew();
      }
      
      const currentId = person.pilot_id || person.attendant_id;
      // Mevcut kişiyi listeden çıkar
      setAvailableStaff(staffList.filter(s => (s.pilot_id || s.attendant_id) !== currentId));
    } catch (err) {
      console.error("Personel listesi çekilemedi", err);
    }
  };

  const handleSubmitChange = async () => {
    if (!newSelectedId) return alert("Lütfen yeni bir personel seçin.");

    try {
      await replaceCrewMember({
        flight_number: flight_number,
        old_id: personToReplace.pilot_id || personToReplace.attendant_id,
        new_id: newSelectedId,
        role: selectedRole
      });
      
      alert("Değişiklik Başarılı!");
      setIsModalOpen(false);
      window.location.reload(); 

    } catch (err) {
      alert("Hata oluştu: " + (err.response?.data?.error || err.message));
    }
  };

  // --- TABLO BİLEŞENİ ---
  const TableSection = ({ title, items, role, columns, colorClass, editable = true }) => (
    <div className="mb-10 animate-fade-in-up">
      <h3 className={`text-xl font-bold mb-4 flex items-center ${colorClass}`}>
        <span className="mr-2">●</span> {title} 
        <span className="ml-2 text-sm font-normal text-gray-500 bg-gray-100 px-2 py-1 rounded-full">
          {items?.length || 0} Kişi
        </span>
      </h3>
      <div className="overflow-x-auto bg-white shadow-md rounded-xl border border-gray-100">
        <table className="min-w-full">
          <thead className="bg-gray-50 border-b">
            <tr>
              {columns.map((col, idx) => <th key={idx} className="py-3 px-6 text-left text-xs font-bold text-gray-500 uppercase">{col.label}</th>)}
              {isAdmin && editable && <th className="py-3 px-6 text-right">Actions</th>}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {items && items.length > 0 ? (
              items.map((row, idx) => (
                <tr key={idx} className="hover:bg-gray-50 transition duration-150">
                  {columns.map((col, cIdx) => (
                    <td key={cIdx} className="py-4 px-6 text-sm text-gray-700 whitespace-nowrap">
                      {col.render ? col.render(row) : row[col.key]}
                    </td>
                  ))}
                  
                  {/* Change Butonu: Sadece Admin ve Editable ise görünür */}
                  {isAdmin && editable && (
                    <td className="py-4 px-6 text-right">
                      <button 
                        onClick={() => handleOpenModal(row, role)}
                        className="text-blue-600 hover:text-blue-800 text-sm font-semibold underline px-3 py-1 rounded hover:bg-blue-50 transition"
                      >
                        Change
                      </button>
                    </td>
                  )}
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={columns.length + (isAdmin && editable ? 1 : 0)} className="py-8 text-center text-gray-400 italic">
                  Liste boş.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );

  return (
    <div className="p-2 relative">
      {/* 1. PİLOTLAR */}
      <TableSection 
        title="Flight Crew" 
        role="pilot"
        items={flight_crew}
        colorClass="text-indigo-700"
        editable={true} 
        columns={[
          { label: "ID", key: "pilot_id", render: r => <span className="font-mono font-bold text-indigo-600">{r.pilot_id}</span> },
          { label: "Name", key: "name", render: r => <span className="font-medium text-gray-900">{r.name}</span> },
          { label: "Level", key: "seniority_level", render: r => (
              <span className={`px-2 py-1 rounded text-xs font-bold capitalize ${
                r.seniority_level === 'senior' ? 'bg-indigo-100 text-indigo-700' : 'bg-gray-100 text-gray-600'
              }`}>
                {r.seniority_level}
              </span>
            ) 
          }
        ]} 
      />
      
      {/* 2. KABİN EKİBİ */}
      <TableSection 
        title="Cabin Crew" 
        role="cabin"
        items={cabin_crew}
        colorClass="text-pink-600"
        editable={true} 
        columns={[
          { label: "ID", key: "attendant_id", render: r => <span className="font-mono font-bold text-pink-600">{r.attendant_id}</span> },
          { label: "Name", key: "name", render: r => <span className="font-medium text-gray-900">{r.name}</span> },
          { label: "Type", key: "attendant_type", render: r => (
              <span className={`px-2 py-1 rounded text-xs font-bold capitalize ${
                r.attendant_type === 'chief' ? 'bg-pink-100 text-pink-700' : 
                r.attendant_type === 'chef' ? 'bg-yellow-100 text-yellow-700' : 'bg-gray-100 text-gray-600'
              }`}>
                {r.attendant_type}
              </span>
            )
          }
        ]} 
      />

      {/* 3. YOLCULAR (Değiştirilemez) */}
      <TableSection 
        title="Passengers" 
        role="passenger"
        items={passengers}
        colorClass="text-blue-600"
        editable={false} 
        columns={[
          { label: "ID", key: "passenger_id", render: r => <span className="font-mono font-bold text-blue-600">{r.passenger_id}</span> },
          { label: "Name", key: "name", render: r => <span className="font-medium text-gray-900">{r.name}</span> },
          { label: "Seat", key: "seat_number", render: r => (
              r.seat_number ? 
              <span className="bg-gray-800 text-white px-2 py-1 rounded text-xs font-mono shadow-sm">{r.seat_number}</span> : 
              <span className="text-gray-400 italic text-xs">Unassigned</span>
            )
          },
          { label: "Class", key: "seat_type", render: r => (
              <span className={`text-xs font-bold uppercase tracking-wide ${r.seat_type === 'business' ? 'text-red-600' : 'text-blue-600'}`}>
                {r.seat_type}
              </span>
            )
          }
        ]} 
      />

      {/* --- MODAL --- */}
      {isModalOpen && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 backdrop-blur-sm">
          <div className="bg-white p-6 rounded-xl shadow-2xl w-96 transform transition-all scale-100">
            <h3 className="text-xl font-bold mb-4 text-gray-800 border-b pb-2">Change Crew Member</h3>
            
            <div className="mb-4 p-3 bg-blue-50 border border-blue-100 rounded-lg text-sm">
              <p className="text-blue-500 text-xs font-bold uppercase mb-1">Current Person</p>
              <p className="font-bold text-gray-800 text-lg">{personToReplace?.name}</p>
              <p className="text-gray-500 font-mono text-xs">{personToReplace?.pilot_id || personToReplace?.attendant_id}</p>
            </div>

            <label className="block text-sm font-bold mb-2 text-gray-700">Select Replacement:</label>
            <select 
              className="w-full border border-gray-300 p-2.5 rounded-lg mb-6 focus:ring-2 focus:ring-blue-500 outline-none bg-gray-50"
              value={newSelectedId}
              onChange={(e) => setNewSelectedId(e.target.value)}
            >
              <option value="">-- Choose from List --</option>
              {availableStaff.map(staff => (
                <option key={staff.pilot_id || staff.attendant_id} value={staff.pilot_id || staff.attendant_id}>
                  {staff.name} ({staff.seniority_level || staff.attendant_type})
                </option>
              ))}
            </select>

            <div className="flex justify-end space-x-3 pt-2">
              <button 
                onClick={() => setIsModalOpen(false)}
                className="px-4 py-2 text-gray-600 hover:bg-gray-100 rounded-lg font-medium transition"
              >
                Cancel
              </button>
              <button 
                onClick={handleSubmitChange}
                className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-bold shadow-md transition transform active:scale-95"
              >
                Confirm Change
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}