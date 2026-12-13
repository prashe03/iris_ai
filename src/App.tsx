import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { PredictionProvider } from "./context/PredictionContext";
import { ClassifierPage } from "./pages/ClassifierPage";
import { ExploreFlowersPage } from "./pages/ExploreFlowersPage";
import { HomePage } from "./pages/HomePage";

export function App() {
  return (
    <PredictionProvider>
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/classifier" element={<ClassifierPage />} />
            <Route path="/explore" element={<ExploreFlowersPage />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </PredictionProvider>
  );
}

export default App;
