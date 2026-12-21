import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ClerkProvider } from "@clerk/react";
import { API } from "@/lib/api";

const appearance = { variables: { colorPrimary: "#12408E", fontFamily: "'IBM Plex Sans', sans-serif", borderRadius: "4px" } };

export default function ClerkAuthProvider({ children }) {
  const navigate = useNavigate();
  const [config, setConfig] = useState(null);
  const [unavailable, setUnavailable] = useState(false);

  useEffect(() => {
    let cancelled = false;
    const load = async (attempt = 0) => {
      try {
        const cfg = await (await fetch(`${API}/clerk/config`)).json();
        if (cfg.enabled) return cancelled || setConfig(cfg);
      } catch {}
      if (cancelled) return;
      if (attempt >= 20) return setUnavailable(true);
      setTimeout(() => load(attempt + 1), 1500);
    };
    load();
    return () => { cancelled = true; };
  }, []);

  if (unavailable) return (
    <div role="status" className="max-w-lg mx-auto p-8">
      <p className="text-lg font-semibold text-[var(--navy)]">Sign-in is unavailable right now.</p>
      <p className="mt-2 text-slate-600">Refresh the page to try again.</p>
      <a href="/" className="mt-4 inline-block text-[var(--navy)] underline">Return to the website</a>
    </div>
  );
  if (!config) return <p role="status" className="p-8 text-slate-600">Loading sign-in…</p>;
  return (
    <ClerkProvider
      publishableKey={config.publishable_key}
      proxyUrl={config.proxy_url || undefined}
      appearance={appearance}
      routerPush={(to) => navigate(to)}
      routerReplace={(to) => navigate(to, { replace: true })}
      signInUrl="/sign-in"
      signUpUrl="/sign-up"
      signInFallbackRedirectUrl="/admin"
      signUpFallbackRedirectUrl="/admin"
      afterSignOutUrl="/"
    >
      {children}
    </ClerkProvider>
  );
}
