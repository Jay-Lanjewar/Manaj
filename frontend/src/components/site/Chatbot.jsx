import { useEffect, useRef, useState } from "react";
import { MessageSquare, X, Send } from "lucide-react";
import { INDUSTRIES } from "@/data/site";
import { useSiteContent } from "@/components/site/SiteContentProvider";
import { submitLead, errMsg } from "@/lib/api";
import { MIX_ASK, mixReply } from "@/components/site/chatMix";
import { isPlaceholderEmail } from "@/lib/leadValidation";
import { Turnstile } from "@/components/site/Turnstile";

const MENU = ["View CERGAZ products", "About Manaj", "What is CERGAZ?", "Request a quote"];
const ABOUT = "Manaj Advanced Materials LLP is a specialty gas and gas-handling solutions company founded by highly experienced industry professionals. We combine in-house manufacturing with established manufacturing partnerships to deliver application-specific solutions.";
const CERGAZ = "CERGAZ is the flagship brand of Manaj Advanced Materials LLP, specialising in calibration gas standards and gas-handling products: disposable calibration gas cylinders, flow & pressure regulators and sampling cylinders.";

const STEPS = [
  { key: "name", ask: "May I have your full name?" },
  { key: "company", ask: "Which company are you with? (type '-' to skip)" },
  { key: "email", ask: "What is your email address?" },
  { key: "phone", ask: "Your phone number? (type '-' to skip)" },
  { key: "industry", ask: "Which industry are you in?", options: [...INDUSTRIES, "Other"] },
  { key: "product_interest", ask: "Which product are you interested in?" },
  { key: "message", ask: "Please describe your requirement (application, quantity, any other details)." },
];
const MSG = STEPS.length - 1;
const wantsMix = (p, gasProducts) => !p || gasProducts.includes(p) || p === "Other / Not sure";

const validate = (key, v) => {
  if (key === "name" && v.trim().length < 2) {
    return "Please enter your name.";
  }

  if (key === "email") {
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) {
      return "That email doesn't look right. Please try again.";
    }

    if (isPlaceholderEmail(v)) {
      return "Please enter an email address that can receive messages.";
    }
  }

  if (key === "phone" && v && !/^[0-9+()\-\s]{7,20}$/.test(v)) {
    return "Please enter a valid phone number, or '-' to skip.";
  }

  if (key === "message" && v.trim().length < 15) {
    return "Please share at least 15 characters about your requirement.";
  }

  return null;
};

const match = (t, products) => {
  t = t.toLowerCase();
  if (/quote|price|enquir|buy|order|contact/.test(t)) return "quote";
  if (/cergaz|brand/.test(t)) return "cergaz";
  if (/about|manaj|company|who/.test(t)) return "about";
  return products.find((p) => p.name.toLowerCase().split(/\W+/).some((w) => w.length > 4 && t.includes(w))) || (/product|regulator|cylinder|gas/.test(t) ? "products" : null);
};

export const Chatbot = () => {
  const { PRODUCTS, PRODUCT_NAMES, GAS_PRODUCTS, company } = useSiteContent();
  const about = `${company.description} ${company.approach}`;
  const stepOptions = i => STEPS[i].key === "product_interest" ? PRODUCT_NAMES : STEPS[i].options || [];
  const [open, setOpen] = useState(false);
  const [msgs, setMsgs] = useState([{ from: "bot", text: "Welcome to Manaj Advanced Materials LLP! I'm here to help you find the right CERGAZ calibration gas and gas-handling solution. How can I help?" }]);
  const [options, setOptions] = useState(MENU);
  const [step, setStep] = useState(-1);
  const [lead, setLead] = useState({});
  const [mix, setMix] = useState(null);
  const [input, setInput] = useState("");
  const endRef = useRef(null);
  const [turnstileToken, setTurnstileToken] = useState("");
  const [captchaResetKey, setCaptchaResetKey] = useState(0);
  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs, open]);

  const bot = (text, opts = []) => { setMsgs((m) => [...m, { from: "bot", text }]); setOptions(opts); };

  const startLead = (product = "") => {
    setLead({ product_interest: product });
    setMix(null);

    setTurnstileToken("");
    setCaptchaResetKey((k) => k + 1);

    setStep(0);
    bot(`Great${product ? ` — I'll note your interest in ${product}` : ""}. ${STEPS[0].ask}`);
  };

  const advance = (data, i) => {
    if (STEPS[i].key === "product_interest" && data.product_interest) i += 1;
    setLead(data);
    setStep(i);
    if (i === MSG && !data.mixAsked && wantsMix(data.product_interest, GAS_PRODUCTS)) {
      setLead({ ...data, mixAsked: true });
      setMix({ stage: "ask" });
      return bot(MIX_ASK.text, MIX_ASK.opts);
    }
    bot(STEPS[i].ask, stepOptions(i));
  };

  const showProduct = (p) => bot(`${p.name}: ${p.summary}`, [`Get a quote for ${p.name}`, "View CERGAZ products", "Main menu"]);

  const finish = async (data) => {
    bot("Submitting your enquiry…");
    try {
      const { mixAsked, ...payload } = data;

      if (
        process.env.REACT_APP_TURNSTILE_SITE_KEY &&
        !turnstileToken
      ) {
        setStep(MSG);
        return bot(
          "Please complete the bot verification, then send your requirement again to submit your enquiry."
        );
      }

      await submitLead({
        ...payload,
        source: "Chatbot",
        turnstile_token: turnstileToken,
      });

      setTurnstileToken("");
      setCaptchaResetKey((k) => k + 1);

      setStep(-1);

      bot(
        `Thank you, ${data.name}! Your enquiry has been submitted successfully and received by our team. We will get in touch with you.`,
        ["Main menu"]
      );
    } catch (e) {
      setTurnstileToken("");
      setCaptchaResetKey((k) => k + 1);
      setStep(-1);
      bot(`Sorry, we couldn't submit: ${errMsg(e)}`, [
        "Request a quote",
        "Main menu"
      ]);
    }
  };

  const handle = (raw) => {
    const text = raw.trim();
    if (!text) return;
    setMsgs((m) => [...m, { from: "user", text }]);
    setInput("");
    if (mix) {
      const r = mixReply(mix, text);
      setMix(r.mix);
      if (r.mix) return bot(r.text, r.opts);
      setLead({ ...lead, gas_mixture: r.gas });
      return bot(r.gas ? `Mixture noted: ${r.gas}. ${STEPS[MSG].ask}` : STEPS[MSG].ask);
    }
    if (step >= 0) {
      const s = STEPS[step];
      const v = text === "-" ? "" : text;
      const err = validate(s.key, v);
      if (err) return bot(err, stepOptions(step));
      const next = { ...lead, [s.key]: v };
      if (step === MSG) { setLead(next); return finish(next); }
      return advance(next, step + 1);
    }
    if (text === "Main menu") return bot("What would you like to know?", MENU);
    if (text.startsWith("Get a quote for ")) return startLead(text.replace("Get a quote for ", ""));
    const prod = PRODUCTS.find((p) => p.name === text);
    if (prod) return showProduct(prod);
    if (text === MENU[0]) return bot("Here is the CERGAZ range. Tap a product to learn more:", PRODUCT_NAMES.slice(0, PRODUCTS.length));
    if (text === MENU[1]) return bot(about, ["What is CERGAZ?", "Request a quote", "Main menu"]);
    if (text === MENU[2]) return bot(CERGAZ, ["View CERGAZ products", "Request a quote"]);
    if (text === MENU[3]) return startLead();
    const m = match(text, PRODUCTS);
    if (m === "quote") return startLead();
    if (m === "cergaz") return bot(CERGAZ, ["View CERGAZ products", "Request a quote"]);
    if (m === "about") return bot(about, ["What is CERGAZ?", "Request a quote"]);
    if (m === "products") return bot("Here is the CERGAZ range:", PRODUCT_NAMES.slice(0, PRODUCTS.length));
    if (m) return showProduct(m);
    bot("I can help with product information or take your requirement so our team can reply. Choose an option:", MENU);
  };

  return (
    <>
      <button onClick={() => setOpen(!open)} data-testid="chatbot-toggle" aria-label="Chat"
        className="fixed bottom-5 right-5 z-50 h-14 w-14 rounded-full bg-[var(--green)] text-white shadow-xl flex items-center justify-center hover:scale-105 transition-transform">
        {open ? <X /> : <MessageSquare />}
      </button>
      {open && (
        <div className="fixed bottom-24 right-3 sm:right-5 z-50 w-[calc(100vw-1.5rem)] sm:w-96 h-[70vh] max-h-[560px] bg-white shadow-2xl border border-slate-200 flex flex-col fade-up" data-testid="chatbot-window">
          <div className="bg-[var(--navy)] text-white px-4 py-3">
            <p className="font-display text-xl font-semibold">Manaj Assistant</p>
            <p className="text-xs text-blue-100">CERGAZ calibration gas & gas-handling help</p>
          </div>
          <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-slate-50" data-testid="chatbot-messages">
            {msgs.map((m, i) => (
              <div key={i} className={`max-w-[85%] text-sm px-3 py-2 leading-relaxed ${m.from === "bot" ? "bg-white border border-slate-200" : "ml-auto bg-[var(--navy)] text-white"}`} data-testid={`chat-msg-${m.from}`}>{m.text}</div>
            ))}
            {options.length > 0 && (
              <div className="flex flex-wrap gap-2 pt-1">
                {options.map((o) => (
                  <button key={o} onClick={() => handle(o)} className="text-xs border border-[var(--navy)] text-[var(--navy)] px-2.5 py-1.5 hover:bg-[var(--navy)] hover:text-white transition-colors" data-testid="chat-option">{o}</button>
                ))}
              </div>
            )}
            {step === MSG && (
              <div className="pt-2">
                <Turnstile
                  onToken={setTurnstileToken}
                  resetKey={captchaResetKey}
                />
              </div>
            )}
            <div ref={endRef} />
          </div>
          <form onSubmit={(e) => { e.preventDefault(); handle(input); }} className="flex border-t border-slate-200">
            <input value={input} onChange={(e) => setInput(e.target.value)} maxLength={1000} placeholder="Type your message…" className="flex-1 px-3 py-3 text-sm outline-none" data-testid="chatbot-input" />
            <button className="px-4 text-[var(--navy)]" data-testid="chatbot-send" aria-label="Send"><Send size={18} /></button>
          </form>
        </div>
      )}
    </>
  );
};
