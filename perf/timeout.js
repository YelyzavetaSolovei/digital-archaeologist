import http from 'k6/http';
import { check } from 'k6';
import { Rate } from 'k6/metrics';

const baseURL = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const timeoutResponses = new Rate('lab_timeout_responses');
export const options = {
  vus: 10,
  duration: '30s',
  thresholds: {
    http_req_duration: ['p(95)<500'],
    lab_timeout_responses: ['rate==1'],
  },
};

export default function () {
  const response = http.post(
    `${baseURL}/finds/classify`,
    JSON.stringify({ sample_id: `timeout-${__VU}-${__ITER}` }),
    { headers: { 'Content-Type': 'application/json' } },
  );
  timeoutResponses.add(response.status === 504);
  check(response, {
    'hung lab request is bounded by API timeout': (r) => r.status === 504,
    'timeout response has no traceback': (r) => !String(r.body).includes('Traceback'),
  });
}
