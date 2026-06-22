import client from './client'

export function gradePaper(paperId, sync = true) {
  return client.post(`/papers/${paperId}/grade`, null, {
    params: { sync },
    timeout: 600000,
  })
}

export function fetchPaperResults(paperId) {
  return client.get(`/papers/${paperId}/results`)
}
