import client from './client'

export async function getChromosomes(params = {}) {
  const res = await client.get('/genome/chromosomes', { params })
  return res.data
}

export async function getGenes(params = {}) {
  const res = await client.get('/genome/genes/page', { params })
  return res.data
}

export async function getGene(pk) {
  const res = await client.get(`/genome/genes/${pk}`)
  return res.data
}
