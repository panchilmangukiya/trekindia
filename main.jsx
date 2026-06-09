import React, { createContext, useContext, useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  BrowserRouter,
  Link,
  NavLink,
  Route,
  Routes,
  useNavigate,
  useParams,
  useSearchParams,
} from "react-router-dom";
import "../style.css";

const AuthContext = createContext(null);

async function api(path, options = {}) {
  const response = await fetch(path, {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || data.detail || "Something went wrong.");
  return data;
}

function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    api("/api/auth/me")
      .then(({ user: account }) => setUser(account))
      .finally(() => setReady(true));
  }, []);

  return (
    <AuthContext.Provider value={{ user, setUser, ready }}>
      {children}
    </AuthContext.Provider>
  );
}

function useAuth() {
  return useContext(AuthContext);
}

function Layout({ children }) {
  const { user, setUser } = useAuth();
  const navigate = useNavigate();

  async function logout() {
    await api("/api/auth/logout", { method: "POST" });
    setUser(null);
    navigate("/");
  }

  return (
    <>
      <nav className="site-nav">
        <Link className="brand" to="/">TrekIndia</Link>
        <div className="nav-links">
          <NavLink to="/treks">Treks</NavLink>
          <NavLink to="/plan">Plan trip</NavLink>
          {user ? (
            <>
              <NavLink to="/profile">{user.name}</NavLink>
              <button className="nav-button" type="button" onClick={logout}>Logout</button>
            </>
          ) : (
            <NavLink to="/login">Login</NavLink>
          )}
        </div>
      </nav>
      <main>{children}</main>
    </>
  );
}

function Filters({ initial = {}, compact = false }) {
  const navigate = useNavigate();
  const [filters, setFilters] = useState({
    difficulty: initial.difficulty || "all",
    availability: initial.availability || "all",
    season: initial.season || "all",
    remoteness: initial.remoteness || "all",
  });

  function update(event) {
    setFilters({ ...filters, [event.target.name]: event.target.value });
  }

  function submit(event) {
    event.preventDefault();
    navigate(`/treks?${new URLSearchParams(filters)}`);
  }

  return (
    <form className={compact ? "finder-panel" : "home-finder"} onSubmit={submit}>
      <Select name="difficulty" label="Difficulty" value={filters.difficulty} onChange={update}
        options={[["all", "Any difficulty"], ["Easy", "Easy"], ["Moderate", "Moderate"], ["Difficult", "Difficult"]]} />
      <Select name="availability" label="Availability" value={filters.availability} onChange={update}
        options={[["all", "Any availability"], ["Open", "Open season"], ["Limited", "Limited window"], ["Permits", "Permit based"]]} />
      <Select name="season" label="Best time" value={filters.season} onChange={update}
        options={[["all", "Any month"], ["Mar-May", "Mar-May"], ["Jun-Sep", "Jun-Sep"], ["Oct-Nov", "Oct-Nov"], ["Dec-Feb", "Dec-Feb"]]} />
      <Select name="remoteness" label="Trek style" value={filters.remoteness} onChange={update}
        options={[["all", "Any style"], ["Remote", "Remote"], ["Offbeat", "Less explored"], ["Popular", "Popular"]]} />
      <button type="submit">{compact ? "Find treks" : "Show recommended treks"}</button>
    </form>
  );
}

function Select({ label, options, ...props }) {
  return (
    <label>{label}
      <select {...props}>
        {options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
      </select>
    </label>
  );
}

function TrekCard({ trek }) {
  return (
    <article className="trek-card">
      <img src={trek.image} alt={`${trek.name} trek landscape`} />
      <div className="trek-body">
        <div className="trek-heading">
          <div><h3>{trek.name}</h3><p>{trek.state}</p></div>
          <span>{trek.duration}</span>
        </div>
        {["Remote", "Offbeat"].includes(trek.remoteness) && <span className="remote-badge">Less explored</span>}
        <p>{trek.summary}</p>
        <div className="meta-row">
          <span>{trek.difficulty}</span>
          <span>{trek.availability}</span>
          <span>{trek.remoteness}</span>
          <span>{trek.best_time}</span>
        </div>
        <Link className="text-link" to={`/treks/${trek.slug}`}>View trek details</Link>
      </div>
    </article>
  );
}

function TrekRow({ eyebrow, title, link, linkText, treks = [] }) {
  return (
    <section className="home-row">
      <div className="row-heading">
        <div><p className="section-label">{eyebrow}</p><h2>{title}</h2></div>
        <Link className="text-link" to={link}>{linkText}</Link>
      </div>
      <div className="trek-grid compact-grid">
        {treks.map((trek) => <TrekCard key={trek.slug} trek={trek} />)}
      </div>
    </section>
  );
}

function Home() {
  const [collections, setCollections] = useState({});
  useEffect(() => {
    api("/api/collections").then(setCollections).catch(() => setCollections({}));
  }, []);

  return (
    <>
      <section className="simple-home">
        <div className="hero-content">
          <p className="eyebrow">Indian trek recommendations</p>
          <h1>Tell us your trek style.</h1>
          <p>Choose your comfort level, travel window, and whether you want a quieter route.</p>
        </div>
        <Filters />
      </section>
      <TrekRow eyebrow="Editor picks" title="Best treks to start with" link="/treks" linkText="View all treks" treks={collections.best} />
      <TrekRow eyebrow="Previous years" title="Most visited treks" link="/treks?remoteness=Popular" linkText="See popular routes" treks={collections.most_visited} />
      <TrekRow eyebrow="Quiet trails" title="Less explored recommendations" link="/treks?remoteness=Offbeat" linkText="Find offbeat treks" treks={collections.less_explored} />
    </>
  );
}

function Treks() {
  const [searchParams] = useSearchParams();
  const filters = Object.fromEntries(searchParams.entries());
  const [result, setResult] = useState({ count: 0, treks: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api(`/api/treks?${searchParams.toString()}`)
      .then(setResult)
      .finally(() => setLoading(false));
  }, [searchParams]);

  return (
    <div className="page-shell">
      <section className="compact-hero">
        <p className="eyebrow">Trek finder</p>
        <h1>Recommended treks for you</h1>
        <p>{loading ? "Finding routes..." : `${result.count} trek${result.count === 1 ? "" : "s"} matched your preferences.`}</p>
      </section>
      <Filters initial={filters} compact />
      <section className="trek-grid">
        {!loading && result.treks.map((trek) => <TrekCard key={trek.slug} trek={trek} />)}
        {!loading && !result.count && <article className="empty-state"><h3>No exact match</h3><p>Try a different season or trek style.</p></article>}
      </section>
    </div>
  );
}

function TrekDetail() {
  const { slug } = useParams();
  const [trek, setTrek] = useState(null);
  useEffect(() => { api(`/api/treks/${slug}`).then(setTrek); }, [slug]);
  if (!trek) return <div className="page-shell"><section className="compact-hero"><h1>Loading trek...</h1></section></div>;

  return (
    <>
      <section className="detail-hero" style={{ backgroundImage: `linear-gradient(90deg, rgba(9,34,31,.82), rgba(9,34,31,.2)), url("${trek.image}")` }}>
        <div><p className="eyebrow">{trek.state}</p><h1>{trek.name}</h1><p>{trek.details}</p></div>
      </section>
      <section className="detail-grid">
        <article>
          <h2>Why go</h2><p>{trek.summary}</p>
          <p>Best time: <strong>{trek.best_time}</strong></p>
          <Link className="primary-action" to={`/plan?trek=${trek.slug}`}>Plan this trek</Link>
        </article>
        <aside className="facts">
          {[["Difficulty", trek.difficulty], ["Availability", trek.availability], ["Trek style", trek.remoteness], ["Season", trek.season], ["Duration", trek.duration], ["Altitude", trek.altitude]]
            .map(([label, value]) => <p key={label}><span>{label}</span>{value}</p>)}
        </aside>
      </section>
    </>
  );
}

function Login() {
  const { setUser } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    try {
      const { user } = await api("/api/auth/login", { method: "POST", body: JSON.stringify(body) });
      setUser(user);
      navigate("/profile");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="page-shell">
      <section className="compact-hero"><p className="eyebrow">Account</p><h1>Login or create your profile</h1></section>
      {error && <div className="notice">{error}</div>}
      <form className="plan-form" onSubmit={submit}>
        <label>Username <input required name="username" placeholder="mountainlover" /></label>
        <label>Your name <input required name="name" placeholder="Aarav Sharma" /></label>
        <label>Email <input required name="email" type="email" placeholder="you@example.com" /></label>
        <button type="submit">Continue</button>
      </form>
    </div>
  );
}

function Profile() {
  const { user, ready } = useAuth();
  if (!ready) return null;
  if (!user) return <Login />;

  return (
    <div className="page-shell">
      <section className="compact-hero"><p className="eyebrow">Profile</p><h1>{user.name}'s trek profile</h1><p>{user.email} · @{user.username}</p></section>
      <section className="profile-grid">
        <article className="profile-card"><h2>Your preferences</h2><p>Discover routes by difficulty, season, availability, and remoteness.</p><Link className="primary-action" to="/">Find recommendations</Link></article>
        <article className="profile-card"><h2>Saved enquiries</h2><p>{user.enquiries.length} trip plans saved.</p><Link className="secondary-action dark" to="/plan">Plan another trip</Link></article>
      </section>
      <section className="profile-list">
        <h2>Recent trip plans</h2>
        {user.enquiries.map((item) => (
          <article className="profile-item" key={item.id}>
            <h3>{item.trekName}</h3><p><strong>Travel month:</strong> {item.month || "Not decided"}</p>
            <p>{item.notes || "No notes added."}</p><Link className="text-link" to={`/treks/${item.trekSlug}`}>Open trek</Link>
          </article>
        ))}
        {!user.enquiries.length && <article className="empty-state"><h3>No saved enquiries yet</h3><Link className="text-link" to="/treks">Explore treks</Link></article>}
      </section>
    </div>
  );
}

function Plan() {
  const { user, setUser, ready } = useAuth();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [treks, setTreks] = useState([]);
  const [message, setMessage] = useState("");

  useEffect(() => { api("/api/treks").then(({ treks }) => setTreks(treks)); }, []);
  if (ready && !user) return <Login />;

  async function submit(event) {
    event.preventDefault();
    const body = Object.fromEntries(new FormData(event.currentTarget));
    const trek = treks.find((item) => item.slug === body.trekSlug);
    try {
      const data = await api("/api/enquiries", {
        method: "POST",
        body: JSON.stringify({ ...body, trekName: trek?.name }),
      });
      setUser(data.user);
      setMessage("Your trip enquiry has been saved.");
      setTimeout(() => navigate("/profile"), 700);
    } catch (err) {
      setMessage(err.message);
    }
  }

  return (
    <div className="page-shell">
      <section className="compact-hero"><p className="eyebrow">Trip planning</p><h1>Plan your next trek</h1></section>
      {message && <div className="notice">{message}</div>}
      <form className="plan-form" onSubmit={submit}>
        <label>Preferred trek
          <select name="trekSlug" defaultValue={searchParams.get("trek") || ""} required>
            <option value="">Choose a trek</option>
            {treks.map((trek) => <option key={trek.slug} value={trek.slug}>{trek.name}</option>)}
          </select>
        </label>
        <label>Travel month <input name="month" placeholder="October" /></label>
        <label>Notes <textarea name="notes" rows="5" placeholder="Fitness level, group size, or questions" /></label>
        <button type="submit">Save enquiry</button>
      </form>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Layout>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/treks" element={<Treks />} />
            <Route path="/treks/:slug" element={<TrekDetail />} />
            <Route path="/login" element={<Login />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/plan" element={<Plan />} />
            <Route path="*" element={<div className="page-shell"><section className="compact-hero"><h1>Page not found</h1></section></div>} />
          </Routes>
        </Layout>
      </BrowserRouter>
    </AuthProvider>
  );
}

createRoot(document.getElementById("root")).render(<App />);
