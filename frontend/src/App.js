import "@/App.css";
import { useEffect } from "react";
import { BrowserRouter, Routes, Route, useLocation, Outlet } from "react-router-dom";
import { SignIn, SignUp } from "@clerk/react";
import ClerkAuthProvider from "@/components/auth/ClerkAuthProvider";
import { Header } from "@/components/site/Header";
import { Footer } from "@/components/site/Footer";
import { Chatbot } from "@/components/site/Chatbot";
import { WhatsAppButton } from "@/components/site/WhatsAppButton";
import { Toaster } from "@/components/ui/sonner";
import Home from "@/pages/Home";
import About from "@/pages/About";
import Products from "@/pages/Products";
import Industries from "@/pages/Industries";
import Quality from "@/pages/Quality";
import Contact from "@/pages/Contact";
import Admin from "@/pages/Admin";
import { SiteContentProvider } from "@/components/site/SiteContentProvider";

const ScrollTop = () => {
  const { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);
  return null;
};

const PublicLayout = () => (
  <>
    <Header />
    <main><Outlet /></main>
    <Footer />
    <Chatbot />
    <WhatsAppButton />
  </>
);

const AuthPage = ({ children }) => (
  <div className="min-h-screen flex items-center justify-center bg-[var(--navy-deep)] grid-bg p-4">{children}</div>
);

const AuthenticatedLayout = () => (
  <ClerkAuthProvider><Outlet /></ClerkAuthProvider>
);

function App() {
  return (
    <BrowserRouter>
      <ScrollTop />
        <Routes>
          <Route element={<SiteContentProvider><PublicLayout /></SiteContentProvider>}>
            <Route path="/" element={<Home />} />
            <Route path="/about" element={<About />} />
            <Route path="/products" element={<Products />} />
            <Route path="/industries" element={<Industries />} />
            <Route path="/quality" element={<Quality />} />
            <Route path="/contact" element={<Contact />} />
          </Route>
          <Route element={<AuthenticatedLayout />}>
            <Route path="/admin" element={<Admin />} />
            <Route path="/sign-in/*" element={<AuthPage><SignIn routing="path" path="/sign-in" signUpUrl="/sign-up" withSignUp /></AuthPage>} />
            <Route path="/sign-up/*" element={<AuthPage><SignUp routing="path" path="/sign-up" signInUrl="/sign-in" /></AuthPage>} />
          </Route>
        </Routes>
      <Toaster position="top-center" />
    </BrowserRouter>
  );
}

export default App;
