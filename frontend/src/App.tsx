import { BrowserRouter, Routes, Route, NavLink, Link } from 'react-router-dom'
import { LayoutDashboard, PlusCircle, Sparkles, Activity, ChevronRight } from 'lucide-react'
import { BriefForm } from './pages/BriefForm'
import { PlanView } from './pages/PlanView'
import { Dashboard } from './pages/Dashboard'
import './index.css'

function App() {
  return (
    <BrowserRouter>
      <div className="app-shell">
        <aside className="sidebar">
          <Link to="/" className="brand-lockup">
            <span className="brand-mark"><Sparkles size={21} /></span>
            <span><strong>spend it right</strong><small>CREATOR INTELLIGENCE</small></span>
          </Link>
          <div className="nav-label">WORKSPACE</div>
          <nav className="side-nav">
            <NavLink to="/" end className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}><LayoutDashboard size={18} /> Overview</NavLink>
            <NavLink to="/brief" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}><PlusCircle size={18} /> New campaign</NavLink>
          </nav>
          <div className="sidebar-bottom">
            <div className="system-status"><span className="status-dot" /><span><b>Workspace ready</b><small>Connect your campaign data</small></span></div>
            <div className="sidebar-foot">Built for smarter creator marketing.</div>
          </div>
        </aside>
        <div className="main-column">
          <header className="topbar"><div className="breadcrumb"><span>Workspace</span><ChevronRight size={14} /><b>Spend It Right</b></div><div className="topbar-right"><span className="live-indicator"><Activity size={14} /> AI workspace</span></div></header>
          <main className="page-content">
            <Routes><Route path="/" element={<Dashboard />} /><Route path="/brief" element={<BriefForm />} /><Route path="/plan/:planId" element={<PlanView />} /></Routes>
          </main>
          <footer className="page-footer">SPEND IT RIGHT <span>·</span> Data-informed creator campaign planning</footer>
        </div>
      </div>
    </BrowserRouter>
  )
}
export default App
