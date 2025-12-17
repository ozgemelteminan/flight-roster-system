import React from 'react';

// RosterPage'den gelen 'data' prop'unu karşılıyoruz
export default function TabularView({ data }) {
  // Veri gelmezse veya boşsa hata vermesin
  if (!data || data.length === 0) {
    return (
      <div className="p-6 text-center text-gray-500 bg-gray-50 rounded border">
        Bu uçuş için henüz bir liste oluşturulmamış.
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden">
        {/* Tablo Başlığı */}
        <thead className="bg-blue-50 text-blue-900 uppercase text-xs font-bold leading-normal">
          <tr>
            <th className="py-3 px-6 text-left">Person ID</th>
            <th className="py-3 px-6 text-left">Name</th>
            <th className="py-3 px-6 text-center">Role / Type</th>
          </tr>
        </thead>
        
        {/* Tablo Gövdesi */}
        <tbody className="text-gray-700 text-sm font-light">
          {data.map((person, index) => (
            <tr key={index} className="border-b border-gray-200 hover:bg-blue-50 transition-colors">
              
              {/* ID Alanı */}
              <td className="py-3 px-6 text-left whitespace-nowrap font-medium font-mono text-blue-600">
                {person.person_id}
              </td>
              
              {/* İsim Alanı */}
              <td className="py-3 px-6 text-left font-semibold">
                {person.name}
              </td>
              
              {/* Rol Alanı (Renkli Etiketler) */}
              <td className="py-3 px-6 text-center">
                <span className={`px-3 py-1 rounded-full text-xs font-bold shadow-sm
                  ${person.person_type === 'Passenger' ? 'bg-green-100 text-green-700 border border-green-200' : ''}
                  ${person.person_type === 'Flight Crew' ? 'bg-indigo-100 text-indigo-700 border border-indigo-200' : ''}
                  ${person.person_type === 'Cabin Crew' ? 'bg-pink-100 text-pink-700 border border-pink-200' : ''}
                `}>
                  {person.person_type}
                </span>
              </td>

            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}