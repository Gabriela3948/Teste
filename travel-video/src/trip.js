// ---- The trip: edit this file to change cities, order or vehicles -------------------------
export const CITIES = {
  goiania:  { name: 'Goiânia',            lat: -16.6869, lon: -49.2648, region: 'Goiás' },
  morro:    { name: 'Morro de São Paulo', lat: -13.3817, lon: -38.9136, region: 'Bahia' },
  salvador: { name: 'Salvador',           lat: -12.9777, lon: -38.5016, region: 'Bahia' },
  rio:      { name: 'Rio de Janeiro',     lat: -22.9068, lon: -43.1729, region: 'Rio de Janeiro' },
  saopaulo: { name: 'São Paulo',          lat: -23.5505, lon: -46.6333, region: 'São Paulo' },
  caldas:   { name: 'Caldas Novas',       lat: -17.7441, lon: -48.6252, region: 'Goiás' },
  brasilia: { name: 'Brasília',           lat: -15.7939, lon: -47.8828, region: 'Distrito Federal' },
  ubatuba:  { name: 'Ubatuba',            lat: -23.4336, lon: -45.0838, region: 'São Paulo' },
};

// [city, vehicle used to get there, sideways bend of the line (so repeated routes don't overlap)]
export const ROUTE = [
  ['goiania'],
  ['salvador', 'car', 0.03],
  ['morro', 'boat', 0.1, 3],      // 4th value: length of the hop in beats (default 4)
  ['salvador', 'boat', -0.04, 3],
  ['goiania', 'car', 0.03],
  ['saopaulo', 'plane', 0.03],
  ['goiania', 'plane', 0.03],
  ['rio', 'car', 0.03],
  ['goiania', 'car', 0.03],
  ['caldas', 'car', 0.04],
  ['brasilia', 'car', 0.04],
  ['goiania', 'car', 0.04],
  ['saopaulo', 'plane', 0.075],
  ['goiania', 'plane', 0.075],
  ['saopaulo', 'plane', 0.12],
  ['goiania', 'plane', 0.12],
  ['ubatuba', 'car', 0.03],
  ['goiania', 'car', 0.03],
];

// ---- Timing, locked to the beat of the music (99.4 bpm) ----------------------------------
export const BEAT = 0.60372;
export const INTRO = 2 * BEAT;      // zoom from space into the first city
export const LEG = 4 * BEAT;        // one hop: take-off, flight, arrival, short hold
export const OUTRO = 4.37;          // pull back to the small globe + total km
export const FPS = 30;
