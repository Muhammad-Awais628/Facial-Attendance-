import ConnectionStatus from "./components/ConnectionStatus";
import "./App.css"

function App() {
  return (
    <div className="app-container">
      <header className="app-header">
        <h1>FaceAttend</h1>
        <p>
          Facial Recognition Attendance System
        </p>
      </header>

      <main className="app-main">
        <ConnectionStatus />
      </main>

      <footer className="app-footer">
        FaceAttend Project 2026
      </footer>
    </div>
  );

}
export default App