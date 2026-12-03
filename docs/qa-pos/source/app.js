const STORAGE_KEY = "pos-sentra-state-v1";

const ACCOUNTS = {
  admin: { password: "admin123", role: "admin", name: "Administrator" },
  kasir: { password: "kasir123", role: "kasir", name: "Kasir 1" },
};

const INITIAL_PRODUCTS = [
  { sku: "PRD-001", name: "Kopi Susu Gula Aren", category: "Minuman", price: 18000, stock: 25 },
  { sku: "PRD-002", name: "Roti Bakar Coklat Keju", category: "Makanan", price: 15000, stock: 3 },
  { sku: "PRD-003", name: "Indomie Goreng Spesial", category: "Makanan", price: 4500, stock: 50 },
  { sku: "PRD-004", name: "Air Mineral 600ml", category: "Minuman", price: 4000, stock: 0 },
  { sku: "PRD-005", name: "Beras Premium 5kg", category: "Kebutuhan Pokok", price: 74500, stock: 10 },
  { sku: "PRD-006", name: "Minyak Goreng 2L", category: "Kebutuhan Pokok", price: 36000, stock: 8 },
  { sku: "PRD-007", name: "Teh Tarik Dingin", category: "Minuman", price: 12000, stock: 1 },
  { sku: "PRD-008", name: "Matcha Latte", category: "Minuman", price: 22000, stock: 15 },
];

const CATEGORIES = ["Semua", "Minuman", "Makanan", "Kebutuhan Pokok"];

function defaultState() {
  return {
    products: INITIAL_PRODUCTS.map((item) => ({ ...item })),
    transactions: [],
    cart: [],
    promo: null,
    includePpn: false,
    session: null,
    trxCounter: 1,
  };
}

function loadState() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return defaultState();
    const parsed = JSON.parse(raw);
    if (!parsed || !Array.isArray(parsed.products)) return defaultState();
    return {
      products: parsed.products,
      transactions: Array.isArray(parsed.transactions) ? parsed.transactions : [],
      cart: Array.isArray(parsed.cart) ? parsed.cart : [],
      promo: parsed.promo || null,
      includePpn: Boolean(parsed.includePpn),
      session: parsed.session || null,
      trxCounter: Number.isFinite(parsed.trxCounter) ? parsed.trxCounter : 1,
    };
  } catch (error) {
    return defaultState();
  }
}

let state = loadState();
let activeCategory = "Semua";
let currentTab = "kasir";
let cartError = "";
let cashError = "";
let editingSku = null;
let receiptTransaction = null;

function saveState() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch (error) {
    showToast("Gagal menyimpan data ke perangkat.");
  }
}

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => Array.from(document.querySelectorAll(selector));

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function money(value) {
  return `Rp ${Math.max(0, Math.round(value)).toLocaleString("id-ID")}`;
}

function todayKey() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function dateKey(iso) {
  const d = new Date(iso);
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}-${m}-${day}`;
}

function formatDateTime(iso) {
  const d = new Date(iso);
  return d.toLocaleString("id-ID", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit", second: "2-digit",
  });
}

function getProduct(sku) {
  return state.products.find((item) => item.sku === sku);
}

function getCartLines() {
  return state.cart
    .map((item) => {
      const product = getProduct(item.sku);
      if (!product) return null;
      return { product, qty: item.qty, lineTotal: product.price * item.qty };
    })
    .filter(Boolean);
}

function getTotals() {
  const subtotal = getCartLines().reduce((sum, line) => sum + line.lineTotal, 0);
  let discount = 0;
  if (state.promo) {
    if (state.promo.type === "percent") discount = subtotal * state.promo.value;
    if (state.promo.type === "fixed") discount = Math.min(state.promo.value, subtotal);
  }
  discount = Math.min(discount, subtotal);
  const taxable = Math.max(0, subtotal - discount);
  const ppn = state.includePpn ? taxable * 0.11 : 0;
  const total = taxable + ppn;
  return { subtotal, discount, ppn, total };
}

function isAdmin() {
  return state.session?.role === "admin";
}

let toastTimer = null;
function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.add("hidden"), 2600);
}

function showError(element, message) {
  if (!element) return;
  element.textContent = message;
  element.classList.remove("hidden");
}

function hideError(element) {
  if (!element) return;
  element.textContent = "";
  element.classList.add("hidden");
}

/* ---------------- AUTH ---------------- */

function clearLoginErrors() {
  hideError($("#error-username"));
  hideError($("#error-password"));
  hideError($("#login-error"));
}

function handleLogin(event) {
  event.preventDefault();
  clearLoginErrors();

  const username = $("#username").value.trim();
  const password = $("#password").value;

  if (!username) {
    showError($("#error-username"), "Username wajib diisi.");
    return;
  }
  if (!password) {
    showError($("#error-password"), "Password wajib diisi.");
    return;
  }

  const account = ACCOUNTS[username];
  if (!account) {
    showError($("#login-error"), `Username "${username}" tidak ditemukan.`);
    return;
  }
  if (account.password !== password) {
    showError($("#login-error"), `Password salah untuk username "${username}".`);
    return;
  }

  state.session = { username, role: account.role, name: account.name };
  saveState();
  $("#username").value = "";
  $("#password").value = "";
  enterApp();
}

function logout() {
  state.session = null;
  saveState();
  $("#app-view").classList.add("hidden");
  $("#login-view").classList.remove("hidden");
  clearLoginErrors();
}

function enterApp() {
  $("#login-view").classList.add("hidden");
  $("#app-view").classList.remove("hidden");
  $("#user-label").textContent = state.session.name;
  $("#role-badge").textContent = state.session.role;

  const adminOnly = isAdmin();
  $('[data-tab="stok"]').classList.toggle("hidden", !adminOnly);
  $('[data-tab="laporan"]').classList.toggle("hidden", !adminOnly);

  if (!adminOnly && (currentTab === "stok" || currentTab === "laporan")) {
    currentTab = "kasir";
  }

  renderAll();
  switchTab(currentTab);
}

/* ---------------- TAB ---------------- */

function switchTab(tab) {
  currentTab = tab;
  $$(".nav-tab").forEach((button) => {
    button.classList.toggle("active", button.dataset.tab === tab);
  });
  $$('section[id^="view-"]').forEach((section) => {
    section.classList.toggle("hidden", section.id !== `view-${tab}`);
  });

  if (tab === "stok") renderStock();
  if (tab === "riwayat") renderTransactions();
  if (tab === "laporan") renderReport();
}

/* ---------------- CATALOG ---------------- */

function renderCategoryFilters() {
  $("#category-filters").innerHTML = CATEGORIES.map((category) => `
    <button type="button" data-testid="filter-${category.replace(/\s+/g, "-").toLowerCase()}"
      data-category="${escapeHtml(category)}"
      class="border px-3 py-1.5 text-xs ${activeCategory === category ? "border-accent bg-accent text-white" : "border-line bg-white text-ink/70 hover:border-ink"}">
      ${escapeHtml(category)}
    </button>
  `).join("");
}

function stockBadge(stock) {
  if (stock === 0) {
    return `<span data-testid="stock-badge" class="inline-block bg-danger/10 text-danger border border-danger/30 px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider">Habis</span>`;
  }
  if (stock <= 5) {
    return `<span data-testid="stock-badge" class="inline-block bg-warn/10 text-warn border border-warn/30 px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider">Stok ${stock}</span>`;
  }
  return `<span data-testid="stock-badge" class="inline-block bg-accent/10 text-accent border border-accent/30 px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider">Stok ${stock}</span>`;
}

function renderProducts() {
  renderCategoryFilters();
  const query = $("#product-search").value.trim().toLowerCase();
  const filtered = state.products.filter((product) => {
    const matchCategory = activeCategory === "Semua" || product.category === activeCategory;
    const matchQuery = !query ||
      product.name.toLowerCase().includes(query) ||
      product.sku.toLowerCase().includes(query);
    return matchCategory && matchQuery;
  });

  $("#catalog-count").textContent = `${filtered.length} produk ditampilkan`;
  $("#catalog-empty").classList.toggle("hidden", filtered.length > 0);

  $("#product-grid").innerHTML = filtered.map((product) => `
    <article data-testid="product-card-${product.sku}" class="bg-white border border-line p-4 flex flex-col">
      <div class="flex items-start justify-between gap-3">
        <span class="font-mono text-[10px] text-ink/45 tracking-wider">${escapeHtml(product.sku)}</span>
        ${stockBadge(product.stock)}
      </div>
      <h3 class="mt-3 font-medium leading-snug min-h-[2.5rem]">${escapeHtml(product.name)}</h3>
      <p class="mt-1 text-xs text-ink/50">${escapeHtml(product.category)}</p>
      <p class="mt-3 font-mono text-lg font-semibold">${money(product.price)}</p>
      <button type="button" data-testid="btn-add-${product.sku}" data-add="${product.sku}"
        ${product.stock === 0 ? "disabled" : ""}
        class="mt-4 w-full border border-ink py-2 text-xs hover:bg-ink hover:text-white disabled:border-line disabled:text-ink/30 disabled:cursor-not-allowed disabled:hover:bg-transparent disabled:hover:text-ink/30">
        ${product.stock === 0 ? "Stok Habis" : "Tambah ke Keranjang"}
      </button>
    </article>
  `).join("");
}

function addToCart(sku) {
  const product = getProduct(sku);
  if (!product || product.stock === 0) return;
  const existing = state.cart.find((item) => item.sku === sku);
  if (existing) {
    if (existing.qty >= product.stock) {
      cartError = `Stok ${product.name} hanya ${product.stock}.`;
    } else {
      existing.qty += 1;
      cartError = "";
    }
  } else {
    state.cart.push({ sku, qty: 1 });
    cartError = "";
  }
  saveState();
  renderCart();
  renderProducts();
}

function changeQty(sku, delta) {
  const item = state.cart.find((entry) => entry.sku === sku);
  const product = getProduct(sku);
  if (!item || !product) return;
  const next = item.qty + delta;
  if (next < 1) {
    state.cart = state.cart.filter((entry) => entry.sku !== sku);
    cartError = "";
  } else if (next > product.stock) {
    cartError = `Stok ${product.name} hanya ${product.stock}.`;
  } else {
    item.qty = next;
    cartError = "";
  }
  saveState();
  renderCart();
}

function setQty(sku, rawValue, previousQty) {
  const product = getProduct(sku);
  const item = state.cart.find((entry) => entry.sku === sku);
  if (!product || !item) return;
  const qty = Number.parseInt(rawValue, 10);
  if (!Number.isFinite(qty) || qty < 1) {
    cartError = "Kuantitas minimal 1.";
    item.qty = previousQty;
  } else if (qty > product.stock) {
    cartError = `Stok ${product.name} hanya ${product.stock}.`;
    item.qty = previousQty;
  } else {
    item.qty = qty;
    cartError = "";
  }
  saveState();
  renderCart();
}

function removeFromCart(sku) {
  state.cart = state.cart.filter((item) => item.sku !== sku);
  cartError = "";
  saveState();
  renderCart();
  renderProducts();
}

/* ---------------- CART & PAYMENT ---------------- */

function renderCart() {
  const lines = getCartLines();
  const totals = getTotals();

  $("#cart-empty").classList.toggle("hidden", lines.length > 0);
  $("#cart-items").innerHTML = lines.map((line) => `
    <div data-testid="cart-item-${line.product.sku}" class="border border-line p-3">
      <div class="flex justify-between gap-3">
        <div class="min-w-0">
          <p class="text-sm font-medium truncate">${escapeHtml(line.product.name)}</p>
          <p class="text-xs text-ink/50 font-mono">${money(line.product.price)}</p>
        </div>
        <button type="button" data-testid="btn-remove-${line.product.sku}" data-remove="${line.product.sku}"
          class="text-xs text-ink/40 hover:text-danger">Hapus</button>
      </div>
      <div class="flex items-center gap-2 mt-3">
        <button type="button" data-testid="btn-dec-${line.product.sku}" data-dec="${line.product.sku}"
          class="w-8 h-8 border border-line text-sm hover:border-ink">-</button>
        <input type="number" min="1" max="${line.product.stock}" value="${line.qty}" data-prev="${line.qty}"
          data-testid="input-qty-${line.product.sku}" data-qty="${line.product.sku}"
          class="qty-input w-14 text-center border border-line py-1.5 text-sm outline-none focus:border-accent">
        <button type="button" data-testid="btn-inc-${line.product.sku}" data-inc="${line.product.sku}"
          class="w-8 h-8 border border-line text-sm hover:border-ink">+</button>
        <span class="ml-auto font-mono text-sm">${money(line.lineTotal)}</span>
      </div>
    </div>
  `).join("");

  if (cartError) showError($("#cart-error"), cartError);
  else hideError($("#cart-error"));

  if (state.promo) {
    const label = state.promo.type === "percent" ? "diskon 10%" : "potongan Rp 5.000";
    showError($("#promo-info"), `Promo ${state.promo.code} aktif: ${label}.`);
    $("#promo-info").classList.remove("text-danger");
    $("#promo-info").classList.add("text-accent");
  } else {
    hideError($("#promo-info"));
  }

  $('[data-testid="summary-subtotal"]').textContent = money(totals.subtotal);
  $('[data-testid="summary-discount"]').textContent = `- ${money(totals.discount)}`;
  $('[data-testid="summary-ppn"]').textContent = money(totals.ppn);
  $('[data-testid="summary-total"]').textContent = money(totals.total);
  $("#include-ppn").checked = state.includePpn;

  const method = $('input[name="payment"]:checked').value;
  $("#cash-section").classList.toggle("hidden", method !== "tunai");
  $("#change-section").classList.toggle("hidden", method !== "tunai");

  const cash = Number.parseInt($("#cash-input").value, 10) || 0;
  const change = method === "tunai" ? Math.max(0, cash - totals.total) : 0;
  $("#change-amount").textContent = money(change);

  if (method === "tunai" && cash < totals.total && cash > 0) {
    showError($("#cash-error"), "Uang diterima kurang dari total bayar.");
  } else if (cashError) {
    showError($("#cash-error"), cashError);
  } else {
    hideError($("#cash-error"));
  }

  const canCheckout = lines.length > 0 && (method === "qris" || cash >= totals.total);
  $("#btn-checkout").disabled = !canCheckout;
}

function applyPromo() {
  const input = $("#promo-input");
  const code = input.value.trim().toUpperCase();
  if (!code) {
    alert("Masukkan kode promo terlebih dahulu.");
    return;
  }

  const { subtotal } = getTotals();
  if (code === "EXPIRED2025") {
    alert("Kode promo EXPIRED2025 sudah kadaluarsa.");
    return;
  }
  if (code === "HEMAT10") {
    if (subtotal < 50000) {
      alert(`Minimal belanja Rp 50.000 untuk HEMAT10. Subtotal Anda ${money(subtotal)}.`);
      return;
    }
    state.promo = { code, type: "percent", value: 0.1 };
  } else if (code === "POTONG5K") {
    state.promo = { code, type: "fixed", value: 5000 };
  } else {
    alert(`Kode promo "${code}" tidak dikenali.`);
    return;
  }

  input.value = "";
  saveState();
  renderCart();
  showToast(`Promo ${code} diterapkan.`);
}

function checkout() {
  const lines = getCartLines();
  if (!lines.length) return;

  const totals = getTotals();
  const method = $('input[name="payment"]:checked').value;
  const cash = method === "tunai" ? Number.parseInt($("#cash-input").value, 10) || 0 : totals.total;
  if (cash < totals.total) return;

  const now = new Date();
  const stamp = `${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, "0")}${String(now.getDate()).padStart(2, "0")}`;
  const id = `TRX-${stamp}-${String(state.trxCounter).padStart(4, "0")}`;
  state.trxCounter += 1;

  const transaction = {
    id,
    createdAt: now.toISOString(),
    cashier: state.session.username,
    cashierName: state.session.name,
    method,
    items: lines.map((line) => ({
      sku: line.product.sku,
      name: line.product.name,
      price: line.product.price,
      qty: line.qty,
      lineTotal: line.lineTotal,
    })),
    subtotal: totals.subtotal,
    discount: totals.discount,
    promo: state.promo?.code || null,
    ppn: totals.ppn,
    total: totals.total,
    paid: cash,
    change: Math.max(0, cash - totals.total),
    status: "Sukses",
  };

  lines.forEach((line) => {
    const product = getProduct(line.product.sku);
    if (product) product.stock = Math.max(0, product.stock - line.qty);
  });

  state.transactions.unshift(transaction);
  state.cart = [];
  state.promo = null;
  state.includePpn = false;
  $("#cash-input").value = "";
  $("#promo-input").value = "";
  saveState();

  receiptTransaction = transaction;
  renderReceipt(transaction);
  $("#receipt-modal").classList.remove("hidden");
  $("#receipt-modal").classList.add("flex");

  renderProducts();
  renderCart();
  if (currentTab === "riwayat") renderTransactions();
  if (currentTab === "laporan") renderReport();
}

function renderReceipt(transaction) {
  const items = transaction.items.map((item) => `
    <div class="flex justify-between gap-3 py-1">
      <span class="min-w-0 truncate">${escapeHtml(item.qty)}x ${escapeHtml(item.name)}</span>
      <span class="font-mono whitespace-nowrap">${money(item.lineTotal)}</span>
    </div>
  `).join("");

  $("#receipt-content").innerHTML = `
    <div class="text-center border-b border-dashed border-line pb-4 mb-4">
      <p class="font-mono text-[10px] uppercase tracking-[0.2em] text-accent">Kasir Sentra</p>
      <p class="text-xs text-ink/50 mt-1">${escapeHtml(transaction.id)}</p>
      <p class="text-xs text-ink/50">${escapeHtml(formatDateTime(transaction.createdAt))}</p>
      <p class="text-xs text-ink/50">Kasir: ${escapeHtml(transaction.cashierName)}</p>
    </div>
    <div class="border-b border-dashed border-line pb-3 mb-3">${items}</div>
    <dl class="space-y-1.5 text-sm">
      <div class="flex justify-between"><dt class="text-ink/60">Subtotal</dt><dd data-testid="receipt-subtotal" class="font-mono">${money(transaction.subtotal)}</dd></div>
      <div class="flex justify-between"><dt class="text-ink/60">Diskon ${transaction.promo ? `(${escapeHtml(transaction.promo)})` : ""}</dt><dd data-testid="receipt-discount" class="font-mono">-${money(transaction.discount)}</dd></div>
      <div class="flex justify-between"><dt class="text-ink/60">PPN 11%</dt><dd data-testid="receipt-ppn" class="font-mono">${money(transaction.ppn)}</dd></div>
      <div class="flex justify-between border-t border-line pt-2 font-semibold"><dt>Total</dt><dd data-testid="receipt-total" class="font-mono">${money(transaction.total)}</dd></div>
      <div class="flex justify-between"><dt class="text-ink/60">Bayar (${escapeHtml(transaction.method)})</dt><dd data-testid="receipt-paid" class="font-mono">${money(transaction.paid)}</dd></div>
      <div class="flex justify-between"><dt class="text-ink/60">Kembalian</dt><dd data-testid="receipt-change" class="font-mono">${money(transaction.change)}</dd></div>
    </dl>
    <p class="text-center text-xs text-ink/45 mt-6 border-t border-dashed border-line pt-4">Terima kasih telah berbelanja.</p>
  `;
}

function closeReceipt() {
  $("#receipt-modal").classList.add("hidden");
  $("#receipt-modal").classList.remove("flex");
  receiptTransaction = null;
}

/* ---------------- STOK ---------------- */

function resetProductForm() {
  editingSku = null;
  $("#product-form").reset();
  $("#edit-sku").value = "";
  $("#form-title").textContent = "Tambah produk";
  $('[data-testid="btn-save-product"]').textContent = "Simpan Produk";
  $("#btn-cancel-edit").classList.add("hidden");
  hideError($("#product-form-error"));
}

function renderStock() {
  const tbody = $("#stock-table");
  tbody.innerHTML = state.products.map((product) => `
    <tr data-testid="stock-row-${product.sku}">
      <td class="px-5 py-3 font-mono text-xs text-ink/50">${escapeHtml(product.sku)}</td>
      <td class="px-5 py-3 font-medium">${escapeHtml(product.name)}</td>
      <td class="px-5 py-3 text-ink/60">${escapeHtml(product.category)}</td>
      <td class="px-5 py-3 text-right font-mono">${money(product.price)}</td>
      <td class="px-5 py-3 text-right font-mono">${product.stock}</td>
      <td class="px-5 py-3 text-right whitespace-nowrap">
        <button type="button" data-testid="btn-edit-${product.sku}" data-edit="${product.sku}" class="text-xs text-accent hover:underline">Edit</button>
        <button type="button" data-testid="btn-delete-${product.sku}" data-delete="${product.sku}" class="text-xs text-danger hover:underline ml-3">Hapus</button>
      </td>
    </tr>
  `).join("");
  $("#stock-count").textContent = `${state.products.length} produk`;
}

function saveProduct(event) {
  event.preventDefault();
  hideError($("#product-form-error"));

  const sku = $("#new-sku").value.trim().toUpperCase();
  const name = $("#new-name").value.trim();
  const category = $("#new-category").value;
  const price = Number.parseInt($("#new-price").value, 10);
  const stock = Number.parseInt($("#new-stock").value, 10);

  if (!sku || !name) {
    showError($("#product-form-error"), "SKU dan nama produk wajib diisi.");
    return;
  }
  if (!Number.isFinite(price) || price < 0) {
    showError($("#product-form-error"), "Harga harus berupa angka lebih dari atau sama dengan 0.");
    return;
  }
  if (!Number.isFinite(stock) || stock < 0) {
    showError($("#product-form-error"), "Stok harus berupa bilangan bulat lebih dari atau sama dengan 0.");
    return;
  }

  const duplicate = state.products.some((item) => item.sku === sku && item.sku !== editingSku);
  if (duplicate) {
    showError($("#product-form-error"), `SKU ${sku} sudah digunakan.`);
    return;
  }

  if (editingSku) {
    const product = getProduct(editingSku);
    if (product) {
      product.sku = sku;
      product.name = name;
      product.category = category;
      product.price = price;
      product.stock = stock;
    }
    showToast("Produk diperbarui.");
  } else {
    state.products.push({ sku, name, category, price, stock });
    showToast("Produk ditambahkan.");
  }

  saveState();
  resetProductForm();
  renderStock();
  renderProducts();
  renderCart();
}

function editProduct(sku) {
  const product = getProduct(sku);
  if (!product) return;
  editingSku = sku;
  $("#new-sku").value = product.sku;
  $("#new-name").value = product.name;
  $("#new-category").value = product.category;
  $("#new-price").value = product.price;
  $("#new-stock").value = product.stock;
  $("#form-title").textContent = "Edit produk";
  $('[data-testid="btn-save-product"]').textContent = "Perbarui Produk";
  $("#btn-cancel-edit").classList.remove("hidden");
  hideError($("#product-form-error"));
  $("#new-sku").focus();
}

function deleteProduct(sku) {
  const product = getProduct(sku);
  if (!product) return;
  if (!confirm(`Hapus produk ${product.name}?`)) return;
  state.products = state.products.filter((item) => item.sku !== sku);
  state.cart = state.cart.filter((item) => item.sku !== sku);
  saveState();
  renderStock();
  renderProducts();
  renderCart();
  showToast("Produk dihapus.");
}

/* ---------------- RIWAYAT & LAPORAN ---------------- */

function visibleTransactions() {
  const query = $("#transaction-search").value.trim().toLowerCase();
  const status = $("#status-filter").value;
  return state.transactions.filter((transaction) => {
    const roleMatch = isAdmin() || dateKey(transaction.createdAt) === todayKey();
    const queryMatch = !query || transaction.id.toLowerCase().includes(query);
    const statusMatch = status === "semua" || transaction.status === status;
    return roleMatch && queryMatch && statusMatch;
  });
}

function renderTransactions() {
  $("#riwayat-note").classList.toggle("hidden", isAdmin());
  if (!isAdmin()) {
    $("#riwayat-note").textContent = "Menampilkan transaksi hari ini saja.";
  }

  const rows = visibleTransactions();
  $("#transaction-empty").classList.toggle("hidden", rows.length > 0);

  $("#transaction-table").innerHTML = rows.map((transaction) => `
    <tr data-testid="transaction-row-${transaction.id}">
      <td class="px-5 py-3 font-mono text-xs">${escapeHtml(transaction.id)}</td>
      <td class="px-5 py-3 text-ink/60">${escapeHtml(formatDateTime(transaction.createdAt))}</td>
      <td class="px-5 py-3">${escapeHtml(transaction.cashier)}</td>
      <td class="px-5 py-3 capitalize text-ink/60">${escapeHtml(transaction.method)}</td>
      <td class="px-5 py-3 text-right font-mono">${money(transaction.total)}</td>
      <td class="px-5 py-3">
        <span data-testid="status-${transaction.id}" class="inline-block border px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider ${
          transaction.status === "Sukses"
            ? "border-accent/30 text-accent bg-accent/5"
            : "border-danger/30 text-danger bg-danger/5"
        }">${escapeHtml(transaction.status)}</span>
      </td>
      <td class="px-5 py-3 text-right">
        ${isAdmin() && transaction.status === "Sukses"
          ? `<button type="button" data-testid="btn-void-${transaction.id}" data-void="${escapeHtml(transaction.id)}" class="text-xs text-danger hover:underline">Void</button>`
          : `<span class="text-xs text-ink/30">-</span>`}
      </td>
    </tr>
  `).join("");
}

function voidTransaction(id) {
  if (!isAdmin()) return;
  if (!confirm(`Void transaksi ${id}?`)) return;
  const transaction = state.transactions.find((item) => item.id === id);
  if (!transaction || transaction.status !== "Sukses") return;
  transaction.status = "Void";
  saveState();
  renderTransactions();
  renderReport();
  showToast(`Transaksi ${id} di-void.`);
}

function renderReport() {
  const successful = state.transactions.filter((item) => item.status === "Sukses");
  const voided = state.transactions.filter((item) => item.status === "Void");
  const revenue = successful.reduce((sum, item) => sum + item.total, 0);
  const lowStock = state.products.filter((item) => item.stock > 0 && item.stock <= 5);
  const outOfStock = state.products.filter((item) => item.stock === 0);

  const cards = [
    ["Transaksi sukses", successful.length, "report-success"],
    ["Total omzet", money(revenue), "report-revenue"],
    ["Transaksi void", voided.length, "report-void"],
    ["Produk stok rendah", lowStock.length + outOfStock.length, "report-low"],
  ];

  $("#report-grid").innerHTML = cards.map(([label, value, testid]) => `
    <div class="bg-white border border-line p-5">
      <p class="text-xs text-ink/50">${escapeHtml(label)}</p>
      <p data-testid="${testid}" class="mt-3 text-2xl font-semibold font-mono">${escapeHtml(value)}</p>
    </div>
  `).join("");

  const notes = [
    ...lowStock.map((item) => `${item.name} (${item.stock})`),
    ...outOfStock.map((item) => `${item.name} (Habis)`),
  ];
  $("#report-low-stock").textContent = notes.length ? notes.join(", ") : "Semua produk memiliki stok aman.";
}

/* ---------------- GLOBAL RENDER & EVENTS ---------------- */

function renderAll() {
  renderProducts();
  renderCart();
  renderStock();
  renderTransactions();
  renderReport();
}

function resetData() {
  if (!confirm("Reset data awal? Seluruh transaksi dan perubahan stok akan dihapus.")) return;
  localStorage.removeItem(STORAGE_KEY);
  state = defaultState();
  activeCategory = "Semua";
  currentTab = "kasir";
  cartError = "";
  cashError = "";
  $("#product-search").value = "";
  $("#cash-input").value = "";
  $("#promo-input").value = "";
  resetProductForm();
  closeReceipt();
  logout();
}

document.addEventListener("DOMContentLoaded", () => {
  $("#login-form").addEventListener("submit", handleLogin);
  $("#btn-logout").addEventListener("click", logout);
  $("#btn-reset").addEventListener("click", resetData);

  $$(".nav-tab").forEach((button) => {
    button.addEventListener("click", () => switchTab(button.dataset.tab));
  });

  $("#product-search").addEventListener("input", renderProducts);
  $("#category-filters").addEventListener("click", (event) => {
    const button = event.target.closest("[data-category]");
    if (!button) return;
    activeCategory = button.dataset.category;
    renderProducts();
  });

  $("#product-grid").addEventListener("click", (event) => {
    const button = event.target.closest("[data-add]");
    if (button) addToCart(button.dataset.add);
  });

  $("#cart-items").addEventListener("click", (event) => {
    const inc = event.target.closest("[data-inc]");
    const dec = event.target.closest("[data-dec]");
    const remove = event.target.closest("[data-remove]");
    if (inc) changeQty(inc.dataset.inc, 1);
    if (dec) changeQty(dec.dataset.dec, -1);
    if (remove) removeFromCart(remove.dataset.remove);
  });

  $("#cart-items").addEventListener("change", (event) => {
    const input = event.target.closest("[data-qty]");
    if (!input) return;
    setQty(input.dataset.qty, input.value, Number.parseInt(input.dataset.prev, 10) || 1);
  });

  $("#btn-clear-cart").addEventListener("click", () => {
    state.cart = [];
    state.promo = null;
    cartError = "";
    $("#promo-input").value = "";
    saveState();
    renderCart();
    renderProducts();
  });

  $("#btn-apply-promo").addEventListener("click", applyPromo);
  $("#include-ppn").addEventListener("change", (event) => {
    state.includePpn = event.target.checked;
    saveState();
    renderCart();
  });

  $$('input[name="payment"]').forEach((radio) => {
    radio.addEventListener("change", () => {
      cashError = "";
      $("#cash-input").value = "";
      renderCart();
    });
  });

  $("#cash-input").addEventListener("input", () => {
    cashError = "";
    renderCart();
  });

  $$("[data-cash]").forEach((button) => {
    button.addEventListener("click", () => {
      const value = button.dataset.cash;
      if (value === "exact") {
        $("#cash-input").value = Math.ceil(getTotals().total);
      } else {
        $("#cash-input").value = value;
      }
      cashError = "";
      renderCart();
    });
  });

  $("#btn-checkout").addEventListener("click", checkout);
  $("#btn-close-receipt").addEventListener("click", closeReceipt);
  $("#btn-done-receipt").addEventListener("click", closeReceipt);
  $("#btn-print-receipt").addEventListener("click", () => window.print());

  $("#product-form").addEventListener("submit", saveProduct);
  $("#btn-cancel-edit").addEventListener("click", resetProductForm);
  $("#stock-table").addEventListener("click", (event) => {
    const edit = event.target.closest("[data-edit]");
    const remove = event.target.closest("[data-delete]");
    if (edit) editProduct(edit.dataset.edit);
    if (remove) deleteProduct(remove.dataset.delete);
  });

  $("#transaction-search").addEventListener("input", renderTransactions);
  $("#status-filter").addEventListener("change", renderTransactions);
  $("#transaction-table").addEventListener("click", (event) => {
    const button = event.target.closest("[data-void]");
    if (button) voidTransaction(button.dataset.void);
  });

  if (state.session && ACCOUNTS[state.session.username]) {
    state.session = {
      username: state.session.username,
      role: ACCOUNTS[state.session.username].role,
      name: ACCOUNTS[state.session.username].name,
    };
    enterApp();
  } else {
    state.session = null;
    $("#login-view").classList.remove("hidden");
  }
});
