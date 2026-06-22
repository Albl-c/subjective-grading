import client from './client'

export function listPapers() {
  return client.get('/papers')
}

export function getPaper(id) {
  return client.get(`/papers/${id}`)
}

export function createPaperReview(data) {
  return client.post('/papers/create-review', data)
}

export function updatePaperReview(paperId, data) {
  return client.put(`/papers/${paperId}/review`, data)
}

export function redistributeScores(paperId) {
  return client.post(`/papers/${paperId}/redistribute-scores`)
}

export function previewScores(totalScore, count) {
  return client.get('/papers/score-preview', { params: { total_score: totalScore, count } })
}

export function parsePaperSpec(file) {
  const form = new FormData()
  form.append('file', file)
  return client.post('/papers/parse-paper-spec', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getPaperSpecTemplateUrl() {
  return '/api/templates/paper-spec'
}

export function updateQuestion(paperId, questionId, data) {
  return client.put(`/papers/${paperId}/questions/${questionId}`, data)
}

export function parseStandardAnswers(file) {
  const form = new FormData()
  form.append('file', file)
  return client.post('/papers/parse-standard-answers', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function uploadStandardAnswers(paperId, file) {
  const form = new FormData()
  form.append('file', file)
  return client.post(`/papers/${paperId}/standard-answers/upload`, form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
