const { test, expect } = require("@playwright/test");
const { PosPage } = require("../pages/PosPage");

test.describe("Kasir Sentra", () => {
  test("kasir tidak melihat tab Manajemen Stok dan Laporan", async ({ page }) => {
    const pos = new PosPage(page);
    await pos.open();
    await pos.login("kasir", "kasir123");

    expect(await pos.isTabVisible("stok")).toBe(false);
    expect(await pos.isTabVisible("laporan")).toBe(false);
    expect(await pos.isTabVisible("riwayat")).toBe(true);
    await expect(page.getByTestId("user-label")).toHaveText("Kasir 1");
  });

  test("transaksi sukses dengan HEMAT10, kembalian, dan pengurangan stok", async ({ page }) => {
    const pos = new PosPage(page);
    await pos.open();
    await pos.login("admin", "admin123");

    await pos.addProductToCart("PRD-001");
    await pos.addProductToCart("PRD-005");
    await expect(pos.subtotal()).toHaveText("Rp 92.500");

    await pos.applyPromo("HEMAT10");
    await expect(pos.promoInfo()).toContainText("HEMAT10 aktif");

    await pos.checkoutCash({ exact: true });
    await expect(pos.receiptModal()).toBeVisible();
    expect(await pos.getReceiptTotal()).toBe("Rp 83.250");
    expect(await pos.getReceiptChange()).toBe("Rp 0");

    await pos.closeReceipt();
    expect(await pos.getStockBadge("PRD-005")).toBe("STOK 9");
  });

  test("produk dengan stok 0 tidak bisa ditambahkan", async ({ page }) => {
    const pos = new PosPage(page);
    await pos.open();
    await pos.login("kasir", "kasir123");

    expect(await pos.isAddButtonDisabled("PRD-004")).toBe(true);
    expect(await pos.getStockBadge("PRD-004")).toBe("HABIS");
    await expect(pos.cartItem("PRD-004")).toHaveCount(0);
  });

  test("tombol bayar disabled saat uang tunai kurang dari total", async ({ page }) => {
    const pos = new PosPage(page);
    await pos.open();
    await pos.login("kasir", "kasir123");

    await pos.addProductToCart("PRD-001");
    await pos.cashInput().fill("10000");
    await expect(pos.cartError()).not.toBeVisible();
    expect(await pos.isCheckoutDisabled()).toBe(true);

    await pos.exactCashButton().click();
    expect(await pos.isCheckoutDisabled()).toBe(false);
  });

  test("kode promo kadaluarsa memunculkan alert error", async ({ page }) => {
    const pos = new PosPage(page);
    await pos.open();
    await pos.login("admin", "admin123");
    await pos.addProductToCart("PRD-001");

    let alertMessage = "";
    page.once("dialog", async (dialog) => {
      alertMessage = dialog.message();
      await dialog.accept();
    });

    await pos.applyPromo("EXPIRED2025");

    expect(alertMessage).toContain("EXPIRED2025");
    expect(alertMessage).toContain("kadaluarsa");
    await expect(pos.promoInfo()).toBeHidden();
  });
});
