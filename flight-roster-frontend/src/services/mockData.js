// =================================================================
// AUTHENTICATION (Login Simülasyonu)
// =================================================================
export const MOCK_AUTH_RESPONSE = {
  // POST /api/token/ cevabı
  refresh: "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.refresh.token.mock",
  access: "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.access.token.mock",
  user_role: "admin" // Frontend'de admin butonlarını göstermek için ekledik
};

// =================================================================
// FLIGHTS (Uçuş Arama / Listeleme)
// =================================================================
export const MOCK_FLIGHTS = [
  // GET /api/v1/flights/ cevabı
  {
    flight_number: "TK1923",
    source: "IST",
    destination: "FRA",
    date: "2025-11-10 14:30",
    vehicle: "Boeing 737",
    status: "Scheduled"
  },
  {
    flight_number: "TK1924",
    source: "FRA",
    destination: "IST",
    date: "2025-11-11 09:15",
    vehicle: "Airbus A320",
    status: "Delayed"
  }
];

// =================================================================
// PLANE VIEW (Koltuk Haritası)
// =================================================================
export const MOCK_ROSTER_DETAILS = {
  // GET /api/v1/rosters/TK1923/plane-view/ cevabı
  flight_number: "TK1923",
  vehicle_type_name: "Boeing 737",
  seat_plan_json: {
    // Frontend'de koltuk çizerken kullanacağınız şablon
    rows: 6,
    cols: ["A", "B", "C", "D", "E", "F"],
    business_rows: [1, 2, 3], // İlk 3 sıra business
    corridor_index: 3 // C ve D arası koridor
  },
  seat_map: [
    { seat_number: "1A", person_type: "Passenger", name: "Ahmet Yılmaz", person_id: "P1" },
    { seat_number: "1B", person_type: "Passenger", name: "Ayşe Kaya", person_id: "P2" },
    { seat_number: "2C", person_type: "Flight Crew", name: "Mehmet Demir", person_id: "P100" }
  ]
};

// =================================================================
// EXTENDED VIEW (Admin Tabloları)
// =================================================================
export const MOCK_EXTENDED_VIEW = {
  // GET /api/v1/rosters/TK1923/extended-view/ cevabı
  flight_crew: [
    { pilot_id: "P1002", name: "CaptainPilot A", seniority_level: "senior", age: 45, nationality: "TR" },
    { pilot_id: "P1009", name: "SecondPilot B", seniority_level: "junior", age: 29, nationality: "TR" }
  ],
  cabin_crew: [
    { attendant_id: "C2005", name: "CabinChief D", attendant_type: "chief", age: 34, nationality: "TR" },
    { attendant_id: "C2011", name: "CabinMember G", attendant_type: "regular", age: 26, nationality: "DE" },
    { attendant_id: "C2003", name: "Chef R", attendant_type: "chef", age: 30, nationality: "IT" }
  ],
  passengers: [
    { passenger_id: "P9012", name: "Passenger H", seat_number: "3A", seat_type: "business", age: 40 },
    { passenger_id: "P9453", name: "Passenger L", seat_number: "4B", seat_type: "business", age: 35 },
    { passenger_id: "P4855", name: "Passenger C", seat_number: "35B", seat_type: "economy", age: 22 }
  ]
};