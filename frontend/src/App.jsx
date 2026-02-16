import React, { useState } from 'react';
import FileDropZone from './components/FileDropZone';
import { getSupportedOutputs } from './utils/formats';

function App() {
  const [files, setFiles] = useState([]);
  const [processing, setProcessing] = useState(false);

  const addFiles = (newFiles) => {
    const filesWithMeta = newFiles.map(file => ({
      file,
      id: Math.random().toString(36).substr(2, 9),
      status: 'pending', // pending, uploading, converting, done, error
      targetFormat: getSupportedOutputs(file.name)[0] || '',
      supportedFormats: getSupportedOutputs(file.name),
      progress: 0,
      resultUrl: null,
      error: null
    }));
    setFiles(prev => [...prev, ...filesWithMeta]);
  };

  const removeFile = (id) => {
    setFiles(prev => prev.filter(f => f.id !== id));
  };

  const updateFileFormat = (id, format) => {
    setFiles(prev => prev.map(f => f.id === id ? { ...f, targetFormat: format } : f));
  };

  const convertFile = async (fileKey) => {
    const fileObj = files.find(f => f.id === fileKey);
    if (!fileObj || !fileObj.targetFormat) return;

    // Update status to uploading
    setFiles(prev => prev.map(f => f.id === fileKey ? { ...f, status: 'uploading', progress: 10 } : f));

    try {
      // 1. Upload
      const formData = new FormData();
      formData.append('file', fileObj.file);

      const uploadRes = await fetch('http://localhost:5000/api/upload', {
        method: 'POST',
        body: formData
      });

      if (!uploadRes.ok) throw new Error('Upload failed');
      const uploadData = await uploadRes.json();

      // Update status to converting
      setFiles(prev => prev.map(f => f.id === fileKey ? { ...f, status: 'converting', progress: 50, serverFilename: uploadData.filename } : f));

      // 2. Convert
      const convertRes = await fetch('http://localhost:5000/api/convert', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          filename: uploadData.filename,
          target_format: fileObj.targetFormat
        })
      });

      if (!convertRes.ok) {
        const err = await convertRes.json();
        throw new Error(err.error || 'Conversion failed');
      }

      const convertData = await convertRes.json();

      // Update status to done
      setFiles(prev => prev.map(f => f.id === fileKey ? {
        ...f,
        status: 'done',
        progress: 100,
        resultUrl: `http://localhost:5000${convertData.download_url}`
      } : f));

    } catch (err) {
      console.error(err);
      setFiles(prev => prev.map(f => f.id === fileKey ? { ...f, status: 'error', error: err.message } : f));
    }
  };

  const convertAll = () => {
    files.forEach(f => {
      if (f.status === 'pending') convertFile(f.id);
    });
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8 font-sans">
      <div className="max-w-4xl mx-auto space-y-8">
        <header className="text-center space-y-2">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-400 to-indigo-500 bg-clip-text text-transparent">
            Universal Converter
          </h1>
          <p className="text-gray-400">Convert generic files securely and locally</p>
        </header>

        <FileDropZone onFilesAdded={addFiles} />

        {files.length > 0 && (
          <div className="bg-gray-800 rounded-xl p-6 shadow-xl space-y-4">
            <div className="flex justify-between items-center pb-4 border-b border-gray-700">
              <h2 className="text-xl font-semibold">Queue ({files.length})</h2>
              <div className="flex gap-2">
                <button
                  onClick={() => setFiles([])}
                  className="px-4 py-2 text-sm text-gray-400 hover:text-white transition-colors"
                >
                  Clear All
                </button>
                <button
                  onClick={convertAll}
                  className="px-6 py-2 bg-blue-600 hover:bg-blue-500 rounded-lg font-medium transition-colors shadow-lg shadow-blue-500/20"
                >
                  Convert All
                </button>
              </div>
            </div>

            <div className="space-y-3">
              {files.map(file => (
                <div key={file.id} className="bg-gray-700/50 rounded-lg p-4 flex items-center gap-4 group">
                  <div className="p-3 bg-gray-700 rounded-lg">
                    <svg className="w-6 h-6 text-gray-300" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>

                  <div className="flex-1 min-w-0">
                    <p className="font-medium truncate" title={file.file.name}>{file.file.name}</p>
                    <p className="text-xs text-gray-400">{(file.file.size / 1024 / 1024).toFixed(2)} MB</p>
                    {file.error && <p className="text-xs text-red-400 mt-1">{file.error}</p>}
                  </div>

                  <div className="flex items-center gap-4">
                    {file.status === 'pending' && (
                      <select
                        value={file.targetFormat}
                        onChange={(e) => updateFileFormat(file.id, e.target.value)}
                        className="bg-gray-900 border border-gray-600 rounded px-2 py-1 text-sm focus:border-blue-500 outline-none"
                      >
                        {file.supportedFormats.map(fmt => (
                          <option key={fmt} value={fmt}>{fmt.toUpperCase()}</option>
                        ))}
                      </select>
                    )}

                    {file.status !== 'pending' && file.status !== 'done' && file.status !== 'error' && (
                      <div className="w-24 bg-gray-600 rounded-full h-2">
                        <div
                          className="bg-blue-500 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${file.progress}%` }}
                        />
                      </div>
                    )}

                    {file.status === 'done' && (
                      <a
                        href={file.resultUrl}
                        download
                        className="p-2 text-green-400 hover:bg-green-400/10 rounded-lg transition-colors"
                        title="Download"
                      >
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                        </svg>
                      </a>
                    )}

                    <button
                      onClick={() => removeFile(file.id)}
                      className="p-2 text-gray-400 hover:text-red-400 hover:bg-red-400/10 rounded-lg transition-colors opacity-0 group-hover:opacity-100"
                    >
                      <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
