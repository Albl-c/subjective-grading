import client from './client'

export function createImportJob(paperId, files) {
  const form = new FormData()
  form.append('paper_id', String(paperId))
  for (const file of files) {
    form.append('files', file)
  }
  return client.post('/import-jobs', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function getImportJob(jobId) {
  return client.get(`/import-jobs/${jobId}`)
}

export function confirmImportJob(jobId) {
  return client.post(`/import-jobs/${jobId}/confirm`)
}
