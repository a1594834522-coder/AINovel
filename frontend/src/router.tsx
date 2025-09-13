import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';
import CreationControl from './components/CreationControl';

export default function AppRouter() {
  return (
    <BrowserRouter>
      <div className="toolbar">
        <div className="inner">
          <div className="brand">AI Novel Creator</div>
          <div className="muted" style={{display:'flex',gap:12}}>
            <Link to="/">创作面板</Link>
            <a href="/docs" target="_blank" rel="noreferrer">API 文档</a>
          </div>
        </div>
      </div>
      <div className="container appear">
        <Routes>
          <Route path="/" element={<CreationControl />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}
