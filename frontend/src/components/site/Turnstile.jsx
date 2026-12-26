import { useEffect, useRef } from "react";

const SITE_KEY = process.env.REACT_APP_TURNSTILE_SITE_KEY || "";

export const Turnstile = ({ onToken, resetKey = 0 }) => {
  const container = useRef(null);
  const widgetId = useRef(null);
  const callback = useRef(onToken);

  useEffect(() => {
    callback.current = onToken;
  }, [onToken]);

  useEffect(() => {
    if (!SITE_KEY || !container.current) return;

    let cancelled = false;

    const render = () => {
      if (
        cancelled ||
        !window.turnstile ||
        !container.current ||
        widgetId.current !== null
      ) return;

      widgetId.current = window.turnstile.render(container.current, {
        sitekey: SITE_KEY,
        callback: (token) => callback.current(token),
        "expired-callback": () => callback.current(""),
        "error-callback": () => callback.current(""),
      });
    };

    if (window.turnstile) {
      render();
    } else {
      let script = document.querySelector(
        "script[data-cloudflare-turnstile]"
      );

      if (!script) {
        script = document.createElement("script");
        script.src =
          "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
        script.async = true;
        script.defer = true;
        script.dataset.cloudflareTurnstile = "true";
        script.onload = render;
        script.onerror = () => callback.current("");
        document.head.appendChild(script);
      } else {
        script.addEventListener("load", render);
      }
    }

    return () => {
      cancelled = true;

      if (widgetId.current !== null && window.turnstile) {
        window.turnstile.remove(widgetId.current);
        widgetId.current = null;
      }
    };
  }, []);

  useEffect(() => {
    if (
      widgetId.current !== null &&
      window.turnstile
    ) {
      callback.current("");
      window.turnstile.reset(widgetId.current);
    }
  }, [resetKey]);

  if (!SITE_KEY) return null;

  return (
    <div className="sm:col-span-2">
      <div ref={container} />
      <p className="text-xs text-slate-500 mt-2">
        Protected against automated submissions by Cloudflare.
      </p>
    </div>
  );
};