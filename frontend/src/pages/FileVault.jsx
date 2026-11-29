import { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { files } from '../api';

export default function FileVaultPage() {
  const [fileList, setFileList] = useState([]);

  const load = () => files.list().then((r) => setFileList(r.data));
  useEffect(() => { load(); }, []);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    await files.upload(fd);
    load();
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="File Encryption Vault"
        subtitle="Upload documents and images protected with AES-256 and SHA-256 integrity checks"
      />

      <GlassCard title="Upload & encrypt" glow>
        <p className="text-sm text-text-muted mb-4">Supported formats: PDF, DOCX, TXT, JPG, PNG</p>
        <input
          type="file"
          onChange={handleUpload}
          className="input-glass file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:bg-accent-violet/30 file:text-text-primary"
          accept=".pdf,.docx,.txt,.jpg,.jpeg,.png"
        />
      </GlassCard>

      <GlassCard title="Encrypted archive">
        {fileList.map((f) => (
          <div key={f.id} className="list-row">
            <div>
              <p className="font-medium text-text-primary">{f.filename}</p>
              <p className="text-xs text-text-muted">{f.type.toUpperCase()} · {(f.size / 1024).toFixed(1)} KB</p>
            </div>
            <span className="badge-safe">Encrypted</span>
          </div>
        ))}
        {!fileList.length && <p className="text-text-muted text-sm">No encrypted files yet.</p>}
      </GlassCard>
    </div>
  );
}
