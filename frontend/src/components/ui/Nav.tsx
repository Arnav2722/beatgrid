import { Link, useLocation } from "react-router-dom";
import { useSession } from "../../context/SessionContext";

interface NavStep {
  path: string;
  code: string;
  label: string;
}

const NAV_STEPS: NavStep[] = [
  { path: "/studio", code: "01", label: "Studio" },
  { path: "/analysis", code: "02", label: "Analysis" },
  { path: "/mix", code: "03", label: "Mix" },
  { path: "/player", code: "04", label: "Player" },
];

export function Nav() {
  const location = useLocation();
  const { slots, mix } = useSession();

  const loadedCount = slots.filter((s) => s.file !== null).length;

  return (
    <header className="fixed top-0 left-0 right-0 z-50 h-16 bg-[#09090b]/95 backdrop-blur-md border-b border-zinc-800/90">
      <div className="w-full h-full px-6 sm:px-10 lg:px-16 flex items-center justify-between gap-6">
        {/* Pure Typography Brand (No Icon) */}
        <Link
          to="/"
          className="text-lg sm:text-xl font-bold tracking-[0.2em] uppercase text-white hover:text-zinc-300 transition-colors shrink-0"
        >
          PHASELOCK
        </Link>

        {/* Pipeline Navigation */}
        <nav
          aria-label="Studio navigation"
          className="flex items-center h-full gap-1 sm:gap-2 overflow-x-auto"
        >
          {NAV_STEPS.map((step) => {
            const isActive = location.pathname === step.path;
            return (
              <Link
                key={step.path}
                to={step.path}
                className={`h-full inline-flex items-center px-3 sm:px-4 text-xs sm:text-sm font-medium transition-colors whitespace-nowrap border-b-2 ${
                  isActive
                    ? "border-white text-white"
                    : "border-transparent text-zinc-500 hover:text-zinc-200"
                }`}
              >
                <span className="font-mono text-[11px] text-zinc-600 mr-1.5 hidden md:inline">
                  {step.code}
                </span>
                {step.label}
              </Link>
            );
          })}
        </nav>

        {/* Session Telemetry */}
        <div className="hidden lg:flex items-center gap-4 font-mono text-xs text-zinc-500 shrink-0">
          <span>
            DECKS:{" "}
            <strong className="text-zinc-200 font-semibold">
              {loadedCount}
            </strong>
          </span>
          {mix?.status === "done" && (
            <Link
              to="/player"
              className="px-2.5 py-1 bg-white text-black font-semibold text-[11px] uppercase tracking-wider hover:bg-zinc-200 transition-colors"
            >
              Mix Ready
            </Link>
          )}
        </div>
      </div>
    </header>
  );
}

export default Nav;
