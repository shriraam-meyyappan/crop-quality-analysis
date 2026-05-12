import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { UploadCloud, CheckCircle2, AlertCircle, Sparkles } from 'lucide-react';
import api from '../api';
import { useNavigate } from 'react-router-dom';

export default function AssessmentNew() {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  
  const [analyzing, setAnalyzing] = useState(false);
  const [saving, setSaving] = useState(false);
  
  const [formData, setFormData] = useState({
    lot_id: `LOT-${Math.floor(Math.random() * 10000)}`,
    grade: '',
    variety: '',
    quality_notes: '',
    defects: '',
    confidence: 0,
    is_manual_override: false
  });

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const selected = acceptedFiles[0];
    if (!selected) return;
    
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setAnalyzing(true);

    try {
      const data = new FormData();
      data.append('file', selected);
      
      const res = await api.post('/assessments/analyze', data);
      const ai = res.data;
      
      setFormData(prev => ({
        ...prev,
        grade: ai.grade,
        variety: ai.variety,
        quality_notes: ai.quality_notes.join(', '),
        defects: ai.defects.join(', '),
        confidence: ai.confidence
      }));
    } catch (err) {
      console.error("AI Analysis failed", err);
    } finally {
      setAnalyzing(false);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': [] },
    multiple: false
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
      is_manual_override: true // If user types, it's an override
    });
  };

  const handleSave = async () => {
    if (!file) return;
    setSaving(true);
    
    try {
      const data = new FormData();
      data.append('file', file);
      data.append('lot_id', formData.lot_id);
      data.append('grade', formData.grade);
      data.append('variety', formData.variety);
      data.append('quality_notes', JSON.stringify(formData.quality_notes.split(',').map(s => s.trim())));
      data.append('defects', JSON.stringify(formData.defects.split(',').map(s => s.trim()).filter(Boolean)));
      data.append('confidence', formData.confidence.toString());
      data.append('is_manual_override', formData.is_manual_override.toString());

      await api.post('/assessments/', data);
      navigate('/history');
    } catch (err) {
      console.error("Save failed", err);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      {/* Upload Column */}
      <div className="space-y-6">
        <div className="card p-6">
          <h2 className="text-lg font-semibold mb-4 text-gray-800">Sample Upload</h2>
          
          {!preview ? (
            <div 
              {...getRootProps()} 
              className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors ${
                isDragActive ? 'border-brand-500 bg-brand-50' : 'border-gray-300 hover:border-brand-400'
              }`}
            >
              <input {...getInputProps()} />
              <UploadCloud className="mx-auto h-12 w-12 text-gray-400 mb-4" />
              <p className="text-gray-600 mb-2">Drag & drop sample image here</p>
              <p className="text-sm text-gray-500">or click to browse</p>
            </div>
          ) : (
            <div className="relative rounded-xl overflow-hidden border border-gray-200">
              <img src={preview} alt="Sample preview" className="w-full h-80 object-cover" />
              <button 
                onClick={() => { setFile(null); setPreview(null); }}
                className="absolute top-4 right-4 bg-white rounded-full p-2 shadow-md hover:bg-gray-100 text-red-500 text-sm font-medium"
              >
                Change Image
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Form Column */}
      <div className="card flex flex-col h-full">
        <div className="p-6 border-b border-gray-100 bg-gray-50 flex justify-between items-center">
          <h2 className="text-lg font-semibold text-gray-800 flex items-center">
            <Sparkles className="w-5 h-5 mr-2 text-brand-600" />
            AI Assessment Results
          </h2>
          {formData.confidence > 0 && (
            <span className={`px-3 py-1 rounded-full text-xs font-medium ${
              formData.confidence > 0.8 ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
            }`}>
              {Math.round(formData.confidence * 100)}% Confidence
            </span>
          )}
        </div>
        
        <div className="p-6 flex-1 space-y-5 overflow-y-auto">
          {analyzing ? (
            <div className="h-full flex flex-col items-center justify-center text-gray-500 space-y-4">
              <Sparkles className="w-8 h-8 animate-pulse text-brand-500" />
              <p>Gemini AI is analyzing the sample...</p>
            </div>
          ) : !file ? (
            <div className="h-full flex flex-col items-center justify-center text-gray-400">
              <AlertCircle className="w-12 h-12 mb-2 opacity-50" />
              <p>Upload an image to see AI suggestions</p>
            </div>
          ) : (
            <>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Lot ID</label>
                <input name="lot_id" value={formData.lot_id} onChange={handleChange} className="input-field bg-gray-50" />
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Grade</label>
                  <select name="grade" value={formData.grade} onChange={handleChange} className="input-field">
                    <option value="">Select...</option>
                    <option value="A">Grade A</option>
                    <option value="B">Grade B</option>
                    <option value="C">Grade C</option>
                    <option value="Uncertain">Uncertain</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Variety</label>
                  <input name="variety" value={formData.variety} onChange={handleChange} className="input-field" />
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Quality Notes</label>
                <textarea name="quality_notes" value={formData.quality_notes} onChange={handleChange} rows={3} className="input-field" />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Defects</label>
                <textarea name="defects" value={formData.defects} onChange={handleChange} rows={2} className="input-field" placeholder="Comma separated" />
              </div>
            </>
          )}
        </div>
        
        <div className="p-6 border-t border-gray-100 bg-gray-50 flex justify-end">
          <button 
            disabled={!file || analyzing || saving}
            onClick={handleSave}
            className="btn-primary w-full md:w-auto min-w-[150px]"
          >
            {saving ? 'Saving...' : (
              <>
                <CheckCircle2 className="w-5 h-5 mr-2" />
                Save Assessment
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}
