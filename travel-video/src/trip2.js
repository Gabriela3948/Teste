// ---- Second trip: 29 round trips from Goiânia ---------------------------------------------
export const CITIES = {
  goiania:    { name: 'Goiânia',             lat: -16.6869, lon: -49.2648, region: 'Goiás' },
  pirenopolis:{ name: 'Pirenópolis',         lat: -15.8517, lon: -48.9594, region: 'Goiás' },
  brasilia:   { name: 'Brasília',            lat: -15.7939, lon: -47.8828, region: 'Distrito Federal' },
  saopaulo:   { name: 'São Paulo',           lat: -23.5505, lon: -46.6333, region: 'São Paulo' },
  betim:      { name: 'Betim',               lat: -19.9678, lon: -44.1983, region: 'Minas Gerais' },
  guangzhou:  { name: 'Guangzhou',           lat: 23.1291,  lon: 113.2644, region: 'China', flag: 'cn' },
  uruacu:     { name: 'Uruaçu',              lat: -14.5237, lon: -49.1396, region: 'Goiás' },
  dourados:   { name: 'Dourados',            lat: -22.2231, lon: -54.8120, region: 'Mato Grosso do Sul' },
  aruana:     { name: 'Aruanã',              lat: -14.9203, lon: -51.0810, region: 'Goiás' },
  mineiros:   { name: 'Mineiros',            lat: -17.5654, lon: -52.5537, region: 'Goiás' },
  prudente:   { name: 'Presidente Prudente', lat: -22.1207, lon: -51.3925, region: 'São Paulo' },
  anapolis:   { name: 'Anápolis',            lat: -16.3281, lon: -48.9530, region: 'Goiás' },
  uberaba:    { name: 'Uberaba',             lat: -19.7472, lon: -47.9381, region: 'Minas Gerais' },
  rioverde:   { name: 'Rio Verde',           lat: -17.7923, lon: -50.9192, region: 'Goiás' },
  maceio:     { name: 'Maceió',              lat: -9.6498,  lon: -35.7089, region: 'Alagoas' },
  nazario:    { name: 'Nazário',             lat: -16.5806, lon: -49.8817, region: 'Goiás' },
  campogrande:{ name: 'Campo Grande',        lat: -20.4697, lon: -54.6201, region: 'Mato Grosso do Sul' },
  rio:        { name: 'Rio de Janeiro',      lat: -22.9068, lon: -43.1729, region: 'Rio de Janeiro' },
  paranaiba:  { name: 'Rio Paranaíba',       lat: -19.1861, lon: -46.2456, region: 'Minas Gerais' },
  barra:      { name: 'Barra do Garças',     lat: -15.8900, lon: -52.2567, region: 'Mato Grosso' },
};

// Every destination is a round trip from Goiânia, in this order.
const STOPS = ['pirenopolis', 'brasilia', 'saopaulo', 'betim', 'pirenopolis', 'guangzhou', 'brasilia', 'brasilia', 'uruacu',
  'dourados', 'aruana', 'mineiros', 'brasilia', 'prudente', 'brasilia', 'brasilia', 'brasilia', 'anapolis', 'uberaba',
  'brasilia', 'pirenopolis', 'rioverde', 'maceio', 'anapolis', 'nazario', 'campogrande', 'rio', 'paranaiba', 'barra'];

// Vehicle: car up to 450 km in a straight line, plane beyond that. Override here if needed.
const VEHICLE = {};
// Every hop lasts 3 beats of the music (a bit faster than the first video); China gets 4 each way: [beats out, beats back]
const LONGER = { guangzhou: [4, 4] };
const MAX_VISITS = 2;   // a city repeated more often than this in STOPS is only shown this many times

const rad = Math.PI / 180;
const km = (a, b) => 6371 * Math.acos(Math.sin(a.lat * rad) * Math.sin(b.lat * rad) + Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.cos((a.lon - b.lon) * rad));
const seen = {};
export const ROUTE = [['goiania']];
STOPS.forEach((key) => {
  if ((seen[key] || 0) >= MAX_VISITS) return;
  const n = seen[key] = (seen[key] || 0) + 1;                 // repeated routes fan out so the lines don't overlap
  const bend = 0.03 + 0.022 * (n - 1);
  const vehicle = VEHICLE[key] || (km(CITIES.goiania, CITIES[key]) <= 450 ? 'car' : 'plane');
  const [out, back] = LONGER[key] || [3, 3];
  ROUTE.push([key, vehicle, bend, out], ['goiania', vehicle, bend, back]);
});

// ---- Timing, locked to the beat of the music (99.4 bpm) ----------------------------------
export const BEAT = 0.60372;
export const INTRO = 2 * BEAT;
export const LEG = 4 * BEAT;        // default hop length (every hop above sets its own)
export const OUTRO = 5.6;
export const FPS = 30;
