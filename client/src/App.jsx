import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Send, Search, LayoutDashboard, Home, CheckCircle, Clock, AlertCircle,
  BarChart3, Zap, Lock, MessageCircle, ArrowRight, ShieldCheck, User,
  Building, Activity
} from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import * as api from './api';

const App = () => {
  const [page, setPage] = useState('home');
  const [stats, setStats] = useState({ categories: {}, statuses: {} });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const { data } = await api.getStats();
      setStats(data);
    } catch (err) { console.error(err); }
  };

  return (
    <div className="layout">
      {/* Side Navigation */}
      <aside className="sidebar">
        <div className="sidebar-logo">
          <h1>CampusSolver</h1>
        </div>
        
        <nav className="nav-links">
          {[
            { id: 'home', icon: <Home size={22}/>, label: 'Overview' },
            { id: 'report', icon: <Send size={22}/>, label: 'File Report' },
            { id: 'track', icon: <Search size={22}/>, label: 'Track Issue' },
            { id: 'admin', icon: <LayoutDashboard size={22}/>, label: 'Admin Portal' }
          ].map(item => (
            <button 
              key={item.id}
              onClick={() => setPage(item.id)}
              className={`nav-item ${page === item.id ? 'active' : ''}`}
            >
              {item.icon} <span>{item.label}</span>
            </button>
          ))}
        </nav>

        <div style={{ marginTop: 'auto', padding: '1rem', borderTop: '1px solid var(--border-color)', opacity: 0.5 }}>
           <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.8rem' }}>
              <ShieldCheck size={14} /> <span>v2.0 Stable</span>
           </div>
        </div>
      </aside>

      {/* Main Container */}
      <main className="main-content">
        <AnimatePresence mode="wait">
          <motion.div
            key={page}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.4 }}
          >
            {page === 'home' && <HomePage stats={stats} setPage={setPage} />}
            {page === 'report' && <ReportPage setPage={setPage} />}
            {page === 'track' && <TrackPage />}
            {page === 'admin' && <AdminPage stats={stats} refreshStats={fetchStats} />}
          </motion.div>
        </AnimatePresence>
      </main>
    </div>
  );
};

const HomePage = ({ stats, setPage }) => {
  const total = Object.values(stats.statuses).reduce((a, b) => a + b, 0);
  const resolved = stats.statuses.Resolved || 0;
  const rate = total > 0 ? ((resolved / total) * 100).toFixed(1) : 0;

  const categoryData = Object.keys(stats.categories).map(k => ({ name: k, count: stats.categories[k] })).sort((a,b) => b.count - a.count).slice(0, 5);
  const COLORS = ['#818cf8', '#34d399', '#fbbf24', '#f87171'];
  const pieData = Object.keys(stats.statuses).map((k) => ({ name: k, value: stats.statuses[k] }));

  return (
    <div>
      <div className="header">
        <h2>Dashboard Overview</h2>
        <p>Live Institutional Analytics & Monitoring</p>
      </div>

      <div className="grid">
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          <div className="card glass">
            <div style={{ display: 'flex', gap: '15px', marginBottom: '1.5rem' }}>
              <Zap color="var(--accent-secondary)" size={32} />
              <h3>Vision & Purpose</h3>
            </div>
            <p style={{ color: 'var(--text-secondary)', fontSize: '1.1rem', lineHeight: '1.7' }}>
              Bridging the gap between students and administration through intelligent automation. 
              Every report is analyzed by Llama-3 to ensure precision routing.
            </p>
            <div style={{ marginTop: '2.5rem', display: 'flex', gap: '1rem' }}>
              <button className="btn-primary" onClick={() => setPage('report')}>
                File New Report <ArrowRight size={18} />
              </button>
            </div>
          </div>

          <div className="glass" style={{ padding: '2rem', height: '350px' }}>
             <h3 style={{ marginBottom: '1.5rem' }}>Top Grievance Categories</h3>
             <ResponsiveContainer width="100%" height="85%">
               <BarChart data={categoryData} layout="vertical" margin={{ left: 50, right: 30 }}>
                 <XAxis type="number" hide />
                 <YAxis dataKey="name" type="category" stroke="#b4bcc5" tick={{fontSize: 11, fill: '#fff'}} width={100} axisLine={false} tickLine={false} />
                 <Tooltip cursor={{fill: 'rgba(255,255,255,0.05)'}} contentStyle={{backgroundColor: '#111928', borderColor: '#818cf8', borderRadius: '8px'}} />
                 <Bar dataKey="count" fill="url(#colorUv)" radius={[0, 4, 4, 0]}>
                 </Bar>
                 <defs>
                  <linearGradient id="colorUv" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0%" stopColor="var(--accent-primary)" stopOpacity={0.8}/>
                    <stop offset="100%" stopColor="var(--accent-secondary)" stopOpacity={1}/>
                  </linearGradient>
                </defs>
               </BarChart>
             </ResponsiveContainer>
          </div>
        </div>

        <div>
          <div className="stats-grid">
            <div className="stat-card glass">
              <Activity size={32} color="var(--accent-primary)" style={{ marginBottom: '10px' }} />
              <h1 style={{ background: 'var(--gradient)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{total}</h1>
              <label>Total Files</label>
            </div>
            <div className="stat-card glass">
              <CheckCircle size={32} color="var(--success)" style={{ marginBottom: '10px' }} />
              <h1 style={{ color: 'var(--success)' }}>{rate}%</h1>
              <label>Success Rate</label>
            </div>
          </div>

          <div className="stat-card glass" style={{ marginTop: '1.5rem', textAlign: 'left', padding: '1.5rem', display: 'flex', flexDirection: 'column', height: '280px' }}>
            <h3 style={{ marginBottom: '10px' }}>Resolution Status</h3>
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value" stroke="none">
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip contentStyle={{backgroundColor: '#111928', borderColor: '#818cf8', borderRadius: '8px'}} />
              </PieChart>
            </ResponsiveContainer>
            <div style={{ display: 'flex', justifyContent: 'center', gap: '15px' }}>
              {pieData.map((entry, i) => (
                 <div key={entry.name} style={{ display: 'flex', alignItems: 'center', gap: '5px', fontSize: '0.8rem' }}>
                    <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: COLORS[i % COLORS.length] }}></span>
                    {entry.name} ({entry.value})
                 </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

const ReportPage = ({ setPage }) => {
  const [formData, setFormData] = useState({ student_name: '', description: '' });
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [analyzingImg, setAnalyzingImg] = useState(false);

  const handleFileChange = async (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      
      setAnalyzingImg(true);
      const imgData = new FormData();
      imgData.append('image', selectedFile);
      
      try {
        const resp = await api.analyzeImage(imgData);
        if (resp.data.description && !formData.description) {
           setFormData(prev => ({...prev, description: resp.data.description}));
        }
      } catch (err) {
        console.error("AI Vision analysis failed", err);
      }
      setAnalyzingImg(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.description) return;
    setLoading(true);
    const data = new FormData();
    data.append('description', formData.description);
    data.append('student_name', formData.student_name || 'Anonymous');
    if (file) data.append('image', file);

    try {
      const resp = await api.reportIssue(data);
      setResult(resp.data);
    } catch (err) { alert("Submission failed."); }
    setLoading(false);
  };

  if (result) {
    return (
      <div className="card glass" style={{ maxWidth: '700px', margin: '0 auto', textAlign: 'center' }}>
        {result.is_duplicate ? (
          <AlertCircle size={60} color="var(--warning)" style={{ margin: '0 auto 1.5rem' }} />
        ) : (
          <CheckCircle size={60} color="var(--success)" style={{ margin: '0 auto 1.5rem' }} />
        )}
        
        <h2 style={{ fontSize: '2rem' }}>
          {result.is_duplicate ? 'Similar Issue Found' : 'Submission Successful'}
        </h2>
        
        {result.is_duplicate ? (
          <div style={{ margin: '1rem 0', padding: '1rem', background: 'rgba(251, 191, 36, 0.1)', borderRadius: '12px', color: 'var(--warning)' }}>
            <p style={{ fontWeight: 'bold' }}>We've merged your ticket with an existing one to expedite resolution.</p>
            <p style={{ fontSize: '0.9rem', marginTop: '0.5rem' }}>{result.duplicate_count} students reported this too.</p>
          </div>
        ) : null}

        <p style={{ margin: '1rem 0', color: 'var(--text-secondary)' }}>Tracking ID: <strong style={{ color: 'white' }}>{result.tracking_id}</strong></p>
        
        <div className="glass" style={{ padding: '2rem', margin: '2rem 0', textAlign: 'left' }}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
            <div>
              <label>Category</label>
              <p style={{ fontWeight: 'bold' }}>{result.analysis.category}</p>
            </div>
            <div>
              <label>Priority</label>
              <span className={`badge status-${result.analysis.priority?.toLowerCase()}`}>
                {result.analysis.priority}
              </span>
            </div>
            <div>
              <label>Department</label>
              <p>{result.analysis.department}</p>
            </div>
            <div>
              <label>Executive</label>
              <p>{result.analysis.executive}</p>
            </div>
          </div>
        </div>

        <button className="btn-primary" style={{ width: 'auto', margin: '0 auto' }} onClick={() => setPage('track')}>Track Status</button>
      </div>
    );
  }

  return (
    <div className="card glass" style={{ maxWidth: '700px', margin: '0 auto' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '15px', marginBottom: '2.5rem' }}>
        <MessageCircle size={32} color="var(--accent-primary)" />
        <h3 style={{ margin: 0 }}>Report an Issue</h3>
      </div>
      
      <form onSubmit={handleSubmit}>
        <label>Complainant Name</label>
        <input 
          placeholder="Anonymous" 
          value={formData.student_name}
          onChange={e => setFormData({...formData, student_name: e.target.value})}
        />

        <label>Grievance Description</label>
        <textarea 
          rows="5" 
          placeholder="Describe the issue in detail..."
          value={formData.description}
          onChange={e => setFormData({...formData, description: e.target.value})}
          required
        />
        
        <label>Attach Evidence</label>
        <div style={{ position: 'relative' }}>
          <input type="file" accept="image/*" onChange={handleFileChange} />
          {analyzingImg && <div style={{ position: 'absolute', top: '-25px', right: '0', display: 'flex', alignItems: 'center', gap: '5px', color: 'var(--accent-secondary)', fontSize: '0.8rem' }}><Clock size={12} className="spin" /> Interpreting Vision Data...</div>}
        </div>
        {preview && <img src={preview} className="img-preview" style={{ width: '100%', borderRadius: '12px', marginTop: '1rem' }} alt="Preview" />}
        
        <button className="btn-primary" disabled={loading} style={{ marginTop: '2rem' }}>
          {loading ? <Clock className="spin" /> : 'Log Report'}
        </button>
      </form>
    </div>
  );
};

const TrackPage = () => {
  const [name, setName] = useState('');
  const [trackId, setTrackId] = useState('');
  const [issues, setIssues] = useState([]);
  const [loading, setLoading] = useState(false);
  const [feedbackInput, setFeedbackInput] = useState({});

  const handleSearch = async () => {
    if (!name && !trackId) return;
    setLoading(true);
    try {
      const { data } = await api.getAllComplaints();
      const results = trackId.trim()
        ? data.filter(c => c.tracking_id.toLowerCase() === trackId.trim().toLowerCase())
        : data.filter(c => c.student_name?.toLowerCase().includes(name.toLowerCase()));
      setIssues(results);
    } catch (err) { console.error(err); }
    setLoading(false);
  };

  const handleFeedbackSubmit = async (tid) => {
    if (!feedbackInput[tid]) return;
    try {
      await api.submitFeedback(tid, { feedback: feedbackInput[tid] });
      setIssues(issues.map(i => i.tracking_id === tid ? { ...i, feedback: feedbackInput[tid] } : i));
      setFeedbackInput({ ...feedbackInput, [tid]: '' });
      alert("Feedback submitted successfully!");
    } catch (err) { alert("Failed to submit feedback."); }
  };

  return (
    <div className="card glass">
      <h3>Live Issue Tracking</h3>
      <div style={{ display: 'flex', gap: '1.5rem', marginTop: '1.5rem' }}>
        <input 
          placeholder="Student name..." 
          value={name}
          onChange={e => { setName(e.target.value); setTrackId(''); }}
          style={{ marginBottom: 0 }}
        />
        <input 
          placeholder="Tracking ID..." 
          value={trackId}
          onChange={e => { setTrackId(e.target.value); setName(''); }}
          style={{ marginBottom: 0 }}
        />
        <button className="btn-primary" style={{ width: 'auto' }} onClick={handleSearch}>
          {loading ? <Clock className="spin" /> : <Search />}
        </button>
      </div>

      <div style={{ marginTop: '3rem' }}>
        {issues.map(issue => (
          <div key={issue.tracking_id} className="glass" style={{ padding: '2rem', marginBottom: '1.5rem', background: 'rgba(255,255,255,0.02)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <h4>{issue.tracking_id}</h4>
              <div style={{ textAlign: 'right' }}>
                <span className={`badge status-${issue.status.toLowerCase().replace(' ', '')}`}>
                  {issue.status}
                </span>
                {issue.duplicate_count > 0 && (
                  <div style={{ marginTop: '8px', fontSize: '0.8rem', color: 'var(--warning)', fontWeight: 'bold' }}>
                    +{issue.duplicate_count} Similar Reports Merged
                  </div>
                )}
              </div>
            </div>
            <p style={{ margin: '1.5rem 0', color: 'var(--text-secondary)' }}>{issue.description}</p>
            {issue.image_url && <img src={issue.image_url} className="complaint-img" style={{ maxWidth: '400px' }} alt="Evidence" />}
            <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', display: 'flex', gap: '20px' }}>
              <span><Building size={16} /> Dept: {issue.department}</span>
              <span><User size={16} /> Exec: {issue.executive}</span>
            </div>
            
            {/* Feedback Section */}
            {(issue.status === 'Resolved' || issue.feedback) && (
              <div style={{ marginTop: '1.5rem', paddingTop: '1.5rem', borderTop: '1px solid rgba(255,255,255,0.1)' }}>
                <h5 style={{ marginBottom: '10px', color: 'var(--text-secondary)' }}>User Feedback</h5>
                {issue.feedback ? (
                  <p style={{ color: 'var(--accent-secondary)', fontStyle: 'italic' }}>"{issue.feedback}"</p>
                ) : (
                  <div style={{ display: 'flex', gap: '10px' }}>
                    <input 
                      placeholder="Was your issue resolved to your satisfaction?" 
                      style={{ marginBottom: 0 }}
                      value={feedbackInput[issue.tracking_id] || ''}
                      onChange={(e) => setFeedbackInput({ ...feedbackInput, [issue.tracking_id]: e.target.value })}
                    />
                    <button className="btn-primary" style={{ width: 'auto' }} onClick={() => handleFeedbackSubmit(issue.tracking_id)}>
                      Submit
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

const AdminPage = ({ stats, refreshStats }) => {
    const [pwd, setPwd] = useState('');
    const [inputPwd, setInputPwd] = useState('');
    const [complaints, setComplaints] = useState([]);

    const load = async () => {
        try {
            const { data } = await api.getAllComplaints();
            setComplaints(data);
        } catch (err) { }
    };

    const handleUpdate = async (tid, status, resolution) => {
        try {
            await api.updateComplaint(tid, { status, resolution });
            load();
            refreshStats();
        } catch (err) { alert("Update failed"); }
    };

    if (pwd !== 'admin2026') {
        return (
            <div className="card glass" style={{ maxWidth: '400px', margin: '0 auto', textAlign: 'center' }}>
                <Lock size={40} color="var(--warning)" style={{ marginBottom: '1rem' }} />
                <h3>Admin Access Required</h3>
                <input 
                    type="password" 
                    placeholder="Enter Access Key" 
                    value={inputPwd}
                    onChange={e => setInputPwd(e.target.value)}
                    onKeyPress={e => e.key === 'Enter' && setPwd(inputPwd)}
                    style={{ marginTop: '1.5rem', textAlign: 'center' }}
                />
                <button className="btn-primary" onClick={() => setPwd(inputPwd)}>Unlock Portal</button>
            </div>
        );
    }

    return (
        <div className="card glass">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2.5rem' }}>
              <h3>Management Backlog</h3>
              <button className="btn-primary" style={{ width: 'auto', padding: '0.5rem 1rem' }} onClick={load}>Refresh</button>
            </div>
            
            <div>
              {complaints.map(c => (
                <div key={c.tracking_id} className="glass" style={{ padding: '2rem', marginBottom: '1.5rem', background: 'rgba(255,255,255,0.01)' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                    <div>
                      <span style={{ fontSize: '0.8rem', color: 'var(--accent-primary)', fontWeight: 'bold' }}>{c.category}</span>
                      <h4 style={{ margin: '5px 0' }}>{c.student_name}</h4>
                      <p style={{ margin: '1rem 0', color: 'var(--text-secondary)' }}>{c.description}</p>
                    </div>
                    <div style={{ textAlign: 'right' }}>
                      <span className={`badge status-${c.status.toLowerCase().replace(' ', '')}`}>{c.status}</span>
                      {c.duplicate_count > 0 && (
                        <div style={{ marginTop: '8px', fontSize: '0.8rem', color: 'var(--warning)', fontWeight: 'bold' }}>
                          +{c.duplicate_count} Duplicates
                        </div>
                      )}
                    </div>
                  </div>
                  
                  <div style={{ marginTop: '1.5rem', display: 'flex', gap: '15px' }}>
                    <select 
                        value={c.status} 
                        onChange={e => handleUpdate(c.tracking_id, e.target.value, c.resolution)}
                        style={{ width: '180px', marginBottom: 0 }}
                    >
                        <option>Submitted</option>
                        <option>In Progress</option>
                        <option>Resolved</option>
                    </select>
                    <input 
                        placeholder="Resolution notes..." 
                        style={{ marginBottom: 0 }}
                        onBlur={e => handleUpdate(c.tracking_id, c.status, e.target.value)}
                        defaultValue={c.resolution}
                    />
                  </div>
                  
                  {c.feedback && (
                    <div style={{ marginTop: '1.5rem', padding: '1rem', background: 'rgba(255,255,255,0.02)', borderRadius: '8px', borderLeft: '3px solid var(--accent-secondary)' }}>
                        <span style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>User Feedback on Resolution:</span>
                        <p style={{ margin: '8px 0 0', color: 'var(--accent-secondary)', fontStyle: 'italic' }}>"{c.feedback}"</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
        </div>
    );
};

export default App;
