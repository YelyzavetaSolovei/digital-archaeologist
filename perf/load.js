import http from 'k6/http';
import { check } from 'k6';

const baseURL = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const ids = ['sample-accepted', 'sample-review', 'sample-ancient', 'sample-4'];

export const options = {
  stages: [
    { duration: '20s', target: 10 },
    { duration: '40s', target: 50 },
    { duration: '60s', target: 50 },
    { duration: '20s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'],
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
  },
};

let index = 0;
export default function () {
  const sample_id = ids[index++ % ids.length];
  const response = http.post(
    `${baseURL}/finds/classify`,
    JSON.stringify({ sample_id }),
    { headers: { 'Content-Type': 'application/json' } },
  );
  check(response, {
    'classify returns 200': (r) => r.status === 200,
    'response identifies requested sample': (r) => {
      try { return JSON.parse(r.body).sample_id === sample_id; } catch (_) { return false; }
    },
  });
}
