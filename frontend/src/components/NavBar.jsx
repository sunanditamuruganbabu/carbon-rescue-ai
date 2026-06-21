import { NavLink } from "react-router-dom";

const LINKS = [
  { to: "/", label: "Calculator" },
  { to: "/simulator", label: "What-If" },
  { to: "/coach", label: "Coach" },
  { to: "/history", label: "History" },
];

export default function NavBar() {
  return (
    <header className="border-b border-ink/10">
      <div className="mx-auto flex max-w-4xl items-center justify-between px-6 py-5">
        <span className="font-display text-xl tracking-tight">Ledger</span>
        <nav aria-label="Main navigation">
          <ul className="flex gap-1">
            {LINKS.map((link) => (
              <li key={link.to}>
                <NavLink
                  to={link.to}
                  end={link.to === "/"}
                  className={({ isActive }) =>
                    `block rounded-sm px-3 py-2 text-sm transition-colors ${
                      isActive
                        ? "bg-ink text-paper"
                        : "text-ink/70 hover:bg-ink/5 hover:text-ink"
                    }`
                  }
                >
                  {link.label}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  );
}
