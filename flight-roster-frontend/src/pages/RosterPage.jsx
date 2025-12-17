import React, { useState, useEffect } from 'react';
import { useParams, useLocation } from 'react-router-dom';
import TabularView from '../components/TabularView';
import PlaneView from '../components/PlaneView';
import ExtendedView from '../components/ExtendedView';
import { getTabularView, getExtendedView, getPlaneView, createRoster, getUserInfo } from '../services/api';

export default function RosterPage() {
  const { flightNumber } = useParams();
  const location = useLocation();
  const totalPassengers = location.state?.totalPassengers || 1;
  
  const [isAdmin, setIsAdmin] = useState(false);
  const [roleChecked, setRoleChecked] = useState(false);
  const [activeTab, setActiveTab] = useState('plane');
  
  const [rosterData, setRosterData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [rosterExists, setRosterExists] = useState(true);

  useEffect(() => {
    const checkUserRole = async () => {
      try {
        const userInfo = await getUserInfo();
        if (userInfo.is_superuser) {
          setIsAdmin(true);
          setActiveTab('tabular');
        } else {
          setIsAdmin(false);
          setActiveTab('plane');
        }
      } catch (err) {
        setIsAdmin(false);
      } finally {
        setRoleChecked(true);
      }
    };
    checkUserRole();
  }, []);

  const fetchData = async () => {
    if (!roleChecked) return;
    setLoading(true);
    setError(null);
    try {
      let data;
      if (activeTab === 'tabular') data = await getTabularView(flightNumber);
      else if (activeTab === 'extended') data = await getExtendedView(flightNumber);
      else if (activeTab === 'plane') data = await getPlaneView(flightNumber);
      setRosterData(data);
      setRosterExists(true);
    } catch (err) {
      if (err.response && err.response.status === 404) {
        setRosterExists(false);
        setError(null);
      } else {
        setError("Veri yüklenirken hata oluştu.");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (roleChecked) fetchData();
  }, [flightNumber, activeTab, roleChecked]);

  const handleGenerateRoster = async () => {
    try {
      setLoading(true);
      await createRoster(flightNumber);
      setRosterExists(true);
      await fetchData(); 
    } catch (err) {
      setError(err.response?.data?.error || "Roster oluşturulamadı.");
      setLoading(false);
    }
  };

  const handleTabChange = (tabName) => {
    if (tabName === activeTab) return;
    setRosterData(null);
    setActiveTab(tabName);
  };

  if (!roleChecked) return <div className="flex justify-center items-center h-screen">Checking permissions...</div>;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Flight: {flightNumber}</h1>
        {isAdmin && rosterExists && (
          <div className="space-x-2">
            {['tabular', 'extended', 'plane'].map((tab) => (
              <button key={tab} onClick={() => handleTabChange(tab)} className={`px-4 py-2 rounded font-medium capitalize transition ${activeTab === tab ? 'bg-blue-600 text-white shadow' : 'bg-white text-gray-600 hover:bg-gray-100'}`}>{tab} View</button>
            ))}
          </div>
        )}
      </div>

      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100 min-h-[400px]">
        {loading || (rosterExists && !rosterData) ? (
            <div className="flex flex-col items-center justify-center h-64"><div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div><p className="mt-4 text-gray-500">Loading...</p></div>
        ) : !rosterExists ? (
            <div className="text-center py-16">
                <h3 className="text-xl font-bold text-gray-700 mb-2">Roster Not Generated</h3>
                {isAdmin ? (
                  <button onClick={handleGenerateRoster} className="bg-green-600 text-white font-bold py-3 px-8 rounded-lg shadow-md hover:bg-green-700 transition transform hover:scale-105">Generate Roster</button>
                ) : (
                  <p className="text-red-500">Flight roster is not ready yet.</p>
                )}
            </div>
        ) : (
            <>
                {/* --- GÜNCELLEME BURADA: isAdmin prop'unu ekledik --- */}
                {!isAdmin && <PlaneView data={rosterData} totalPassengers={totalPassengers} isAdmin={isAdmin} />}

                {isAdmin && (
                  <>
                    {activeTab === 'tabular' && <TabularView data={rosterData} />}
                    {activeTab === 'extended' && <ExtendedView data={rosterData} />}
                    {activeTab === 'plane' && <PlaneView data={rosterData} totalPassengers={totalPassengers} isAdmin={isAdmin} />}
                  </>
                )}
            </>
        )}
      </div>
    </div>
  );
}