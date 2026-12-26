import { useEffect, useState } from "react";

const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const money = (n) => `₹${n.toFixed(2)}`;

async function api(path, body, token) {
  const res = await fetch(`/api/${path}/`, {
    method: body ? "POST" : "GET",
    headers: { "Content-Type": "application/json", ...(token && { Authorization: `Token ${token}` }) },
    body: body && JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || data.detail || "Server error. Check that Django and MySQL are running.");
  return data;
}

export default function App() {
  const [page, setPage] = useState("products");
  const [user, setUser] = useState(() => load("user", null));
  const [cart, setCart] = useState(() => load("cart", []));
  const [data, setData] = useState({ products: [], restaurants: [] });
  const [orders, setOrders] = useState([]);
  const [msg, setMsg] = useState("");

  useEffect(() => { api("catalog").then(setData).catch((e) => setMsg(e.message)); }, []);
  useEffect(() => localStorage.setItem("user", JSON.stringify(user)), [user]);
  useEffect(() => localStorage.setItem("cart", JSON.stringify(cart)), [cart]);
  useEffect(() => {
    if (page === "orders" && user) api("orders", null, user.token).then(setOrders).catch((e) => setMsg(e.message));
  }, [page, user]);

  const go = (p) => { setPage(p); setMsg(""); };
  const change = (item, by) => setCart((c) => {
    const found = c.find((x) => x.id === item.id);
    if (!found) return [...c, { ...item, quantity: 1 }];
    return c.map((x) => x.id === item.id ? { ...x, quantity: Math.min(50, x.quantity + by) } : x).filter((x) => x.quantity > 0);
  });
  const total = cart.reduce((s, x) => s + x.price * x.quantity, 0);

  async function submit(e, action) {
    e.preventDefault();
    const form = Object.fromEntries(new FormData(e.target));
    try {
      if (action === "orders") {
        const o = await api("orders", { ...form, items: cart }, user.token);
        setCart([]); setPage("orders"); setMsg(`Order ${o.id} placed. Pay on delivery.`);
      } else {
        setUser(await api(action, form)); go("products");
      }
    } catch (err) { setMsg(err.message); }
  }

  const grid = (items) => items.length ? (
    <div className="grid">{items.map((i) => (
      <article key={i.id}>
        {i.image && <img src={i.image} alt={i.name} />}
        <h3>{i.name}</h3><p>{i.description}</p>
        <div className="row"><b>{money(i.price)}</b><button onClick={() => { change(i, 1); setMsg(`${i.name} added to cart.`); }}>Add to cart</button></div>
      </article>))}
    </div>) : <p>Nothing here yet. Add items in the admin panel.</p>;

  const tab = (id, label) => <button className={page === id ? "tab on" : "tab"} onClick={() => go(id)}>{label}</button>;

  return (<>
    <header>
      <strong>ShopDine</strong>
      <nav>
        {tab("products", "Products")}{tab("restaurants", "Restaurants")}
        {tab("cart", `Cart (${cart.reduce((s, x) => s + x.quantity, 0)})`)}
        {user ? <>{tab("orders", "My orders")}<button className="tab" onClick={() => { setUser(null); setOrders([]); go("login"); }}>Log out {user.username}</button></>
              : <>{tab("login", "Log in")}{tab("register", "Register")}</>}
      </nav>
    </header>
    <main>
      {msg && <p className="msg" role="status">{msg}</p>}
      {page === "products" && <><h1>Products</h1>{grid(data.products)}</>}
      {page === "restaurants" && <><h1>Restaurant menus</h1>{data.restaurants.map((r) => <section key={r.id}><h2>{r.name}</h2><p>{r.address}</p>{grid(r.menu)}</section>)}</>}
      {page === "cart" && <><h1>Your cart</h1>
        {!cart.length && <p>Your cart is empty. Add a product or a dish.</p>}
        {cart.map((x) => <div className="row line" key={x.id}><span>{x.name}</span>
          <span><button aria-label={`Remove one ${x.name}`} onClick={() => change(x, -1)}>−</button> {x.quantity} <button aria-label={`Add one ${x.name}`} onClick={() => change(x, 1)}>+</button></span>
          <b>{money(x.price * x.quantity)}</b></div>)}
        {cart.length > 0 && <><h2>Total {money(total)}</h2>
          {user ? <form onSubmit={(e) => submit(e, "orders")}>
            <label>Delivery address<textarea name="address" required /></label>
            <label>Phone<input name="phone" type="tel" minLength="7" maxLength="15" required /></label>
            <button>Place order (cash on delivery)</button></form>
          : <button onClick={() => go("login")}>Log in to order</button>}</>}
      </>}
      {page === "orders" && <><h1>My orders</h1>{orders.length ? orders.map((o) => <div className="line" key={o.id}><b>Order {o.id}: {money(o.total)} ({o.status})</b><p>{o.items.join(", ")}</p></div>) : <p>No orders yet.</p>}</>}
      {(page === "login" || page === "register") && <form key={page} onSubmit={(e) => submit(e, page)}>
        <h1>{page === "login" ? "Log in" : "Create account"}</h1>
        <label>Username<input name="username" required /></label>
        <label>Password<input name="password" type="password" minLength={page === "register" ? 8 : 1} required /></label>
        <button>{page === "login" ? "Log in" : "Register"}</button>
      </form>}
    </main>
  </>);
}
