import ComplaintForm from './components/ComplaintForm';
import AIAssistant from './components/AIAssistant';

export default function App() {
  return (
    <div className="app">
      <header className="app-header">
        <div className="logo">
          <span className="logo-icon">QMS</span>
          <div>
            <strong>AIVOA</strong>
            <span>Customer Complaint Management</span>
          </div>
        </div>
      </header>

      <main className="main-layout">
        <ComplaintForm />
        <AIAssistant />
      </main>
    </div>
  );
}
