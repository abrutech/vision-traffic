import { createContext, useState } from "react";
import "./App.css";

import MainFlowView from "./components/MainFlowView";
import NavBar from "./components/NavBar";

export const SidContext = createContext("");

function App() {
  const [sid, setSidContext] = useState("");
  return (
    <SidContext.Provider value={sid}>
      <NavBar setSidContext={setSidContext} />
      <MainFlowView setSidContext={setSidContext} />
    </SidContext.Provider>
  );
}

export default App;
