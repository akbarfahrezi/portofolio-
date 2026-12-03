const { expect } = require("@playwright/test");

class PosPage {
  constructor(page) {
    this.page = page;
  }

  // Selectors
  usernameInput() { return this.page.getByTestId("input-username"); }
  passwordInput() { return this.page.getByTestId("input-password"); }
  loginButton() { return this.page.getByTestId("btn-login"); }
  loginError() { return this.page.getByTestId("login-error"); }
  searchInput() { return this.page.getByTestId("input-search"); }
  productCard(sku) { return this.page.getByTestId(`product-card-${sku}`); }
  addButton(sku) { return this.page.getByTestId(`btn-add-${sku}`); }
  cartItem(sku) { return this.page.getByTestId(`cart-item-${sku}`); }
  quantityInput(sku) { return this.page.getByTestId(`input-qty-${sku}`); }
  promoInput() { return this.page.getByTestId("input-promo"); }
  applyPromoButton() { return this.page.getByTestId("btn-apply-promo"); }
  promoInfo() { return this.page.getByTestId("promo-info"); }
  cashInput() { return this.page.getByTestId("input-cash"); }
  exactCashButton() { return this.page.getByTestId("btn-cash-exact"); }
  checkoutButton() { return this.page.getByTestId("btn-checkout"); }
  receiptModal() { return this.page.getByTestId("receipt-modal"); }
  receiptTotal() { return this.page.getByTestId("receipt-total"); }
  receiptChange() { return this.page.getByTestId("receipt-change"); }
  changeAmount() { return this.page.getByTestId("change-amount"); }
  subtotal() { return this.page.getByTestId("summary-subtotal"); }
  stockBadge(sku) { return this.productCard(sku).getByTestId("stock-badge"); }
  navTab(tab) { return this.page.getByTestId(`tab-${tab}`); }
  cartError() { return this.page.getByTestId("cart-error"); }

  // Actions
  async open() {
    await this.page.goto("/");
    await this.page.evaluate(() => document.fonts.ready);
  }

  async login(username, password) {
    await this.usernameInput().fill(username);
    await this.passwordInput().fill(password);
    await this.loginButton().click();
    await expect(this.page.locator("#app-view")).toBeVisible();
  }

  async addProductToCart(sku) {
    await this.addButton(sku).click();
  }

  async setQuantity(sku, value) {
    await this.quantityInput(sku).fill(String(value));
    await this.quantityInput(sku).dispatchEvent("change");
  }

  async applyPromo(code) {
    await this.promoInput().fill(code);
    await this.applyPromoButton().click();
  }

  async checkoutCash({ exact = false, amount } = {}) {
    if (exact) {
      await this.exactCashButton().click();
    } else if (amount !== undefined) {
      await this.cashInput().fill(String(amount));
    }
    await this.checkoutButton().click();
  }

  async closeReceipt() {
    await this.page.getByTestId("btn-close-receipt").click();
  }

  // Assertions helper
  async getReceiptTotal() {
    return (await this.receiptTotal().innerText()).trim();
  }

  async getReceiptChange() {
    return (await this.receiptChange().innerText()).trim();
  }

  async getStockBadge(sku) {
    return (await this.stockBadge(sku).innerText()).trim();
  }

  async isTabVisible(tab) {
    return this.navTab(tab).isVisible();
  }

  async isAddButtonDisabled(sku) {
    return this.addButton(sku).isDisabled();
  }

  async isCheckoutDisabled() {
    return this.checkoutButton().isDisabled();
  }
}

module.exports = { PosPage };
