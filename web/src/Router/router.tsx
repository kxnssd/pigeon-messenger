import { BrowserRouter, Route, Routes } from "react-router-dom";
import AppPage from "../pages/AppPage";
import AuthPage from "../pages/AuthPage";

const Router = () => {
    return (
        <BrowserRouter>
            <Routes>
                <Route path={"/authentication"} element={<AuthPage />} />
                <Route path={"/app"} element={<AppPage />} />
            </Routes>
        </BrowserRouter>
    );
};

export default Router;
