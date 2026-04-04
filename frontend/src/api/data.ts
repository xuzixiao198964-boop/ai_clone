import client from '@/api/client';
import type { DataImport } from '@/types';

export function uploadFile(file: File): Promise<DataImport> {
  const form = new FormData();
  form.append('file', file);
  return client.post('/data/import', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
}

export function listImports(): Promise<DataImport[]> {
  return client.get('/data/imports');
}
