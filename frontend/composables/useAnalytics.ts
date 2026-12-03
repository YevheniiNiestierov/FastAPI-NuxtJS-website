// Native gtag.js analytics (GA4 + Google Ads). No GTM, no consent banner.
// Everything here is client-only and SSR-safe: every browser API is guarded.

export interface AnalyticsItem {
  item_id: string;
  item_name: string;
  item_category?: string;
  price: number;
  quantity: number;
}

// Cart / product shapes coming from the API (price may be a string).
export interface TrackableProduct {
  id?: string | number;
  product_id?: string | number;
  title?: string;
  product_type?: string | null;
  price?: number | string;
  quantity?: number | string;
}

const CURRENCY = 'UAH';
const ATTRIBUTION_STORAGE_KEY = 'attribution';
const PURCHASE_STORAGE_KEY = 'ga_purchases';
const ATTRIBUTION_KEYS = [
  'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content',
  'gclid', 'gbraid', 'wbraid'
];

// Admin / auth pages are never tracked and never load the scripts.
const EXCLUDED_PREFIXES = ['/manager', '/login'];

export const isExcludedPath = (path: string | undefined | null): boolean =>
  !!path && EXCLUDED_PREFIXES.some((p) => path === p || path.startsWith(`${p}/`));

let scriptInjected = false;
const trackedPurchases = new Set<string>();
const viewedItems = new Set<string>();

export const buildItem = (p: TrackableProduct, quantity?: number): AnalyticsItem => {
  const item: AnalyticsItem = {
    item_id: String(p.id ?? p.product_id ?? ''),
    item_name: String(p.title ?? ''),
    price: Number(p.price) || 0,
    quantity: Math.max(1, Math.floor(Number(quantity ?? p.quantity) || 1))
  };
  if (p.product_type) item.item_category = String(p.product_type);
  return item;
};

export function useAnalytics() {
  const config = useRuntimeConfig().public as Record<string, string>;
  const gaId = (config.gaId || '').trim();
  const gadsId = (config.gadsId || '').trim();
  const gadsPurchaseLabel = (config.gadsPurchaseLabel || '').trim();
  const enabled = !!(gaId || gadsId);

  const currentPath = (): string => (import.meta.client ? window.location.pathname : '');

  const canTrack = (): boolean =>
    import.meta.client && enabled && !isExcludedPath(currentPath());

  /** Injects gtag.js once and configures GA4 / Google Ads. Safe to call repeatedly. */
  const init = (): boolean => {
    if (!import.meta.client || !enabled || isExcludedPath(currentPath())) return false;
    if (scriptInjected) return true;
    scriptInjected = true;

    const w = window as any;
    w.dataLayer = w.dataLayer || [];
    w.gtag = function () {
      // gtag.js requires the `arguments` object, not an array
      // eslint-disable-next-line prefer-rest-params
      w.dataLayer.push(arguments);
    };

    const script = document.createElement('script');
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(gaId || gadsId)}`;
    document.head.appendChild(script);

    w.gtag('js', new Date());
    if (gaId) w.gtag('config', gaId, { send_page_view: false });
    if (gadsId) w.gtag('config', gadsId);
    return true;
  };

  const gtag = (...args: unknown[]) => {
    if (!canTrack()) return;
    if (!init()) return;
    (window as any).gtag(...args);
  };

  const pageView = (path?: string, title?: string) => {
    if (!canTrack()) return;
    gtag('event', 'page_view', {
      page_location: window.location.href,
      page_path: path ?? window.location.pathname,
      page_title: title ?? document.title
    });
  };

  const viewItem = (product: TrackableProduct & { slug?: string | null }) => {
    const key = String(product.slug || product.id || '');
    if (!key || viewedItems.has(key)) return;
    viewedItems.add(key);
    const item = buildItem(product, 1);
    gtag('event', 'view_item', {
      currency: CURRENCY,
      value: item.price,
      items: [item]
    });
  };

  const addToCart = (product: TrackableProduct, quantity = 1) => {
    const item = buildItem(product, quantity);
    gtag('event', 'add_to_cart', {
      currency: CURRENCY,
      value: item.price * item.quantity,
      items: [item]
    });
  };

  const removeFromCart = (product: TrackableProduct, quantity = 1) => {
    const item = buildItem(product, quantity);
    gtag('event', 'remove_from_cart', {
      currency: CURRENCY,
      value: item.price * item.quantity,
      items: [item]
    });
  };

  const beginCheckout = (products: TrackableProduct[], value: number) => {
    if (!products.length) return;
    gtag('event', 'begin_checkout', {
      currency: CURRENCY,
      value: Number(value) || 0,
      items: products.map((p) => buildItem(p))
    });
  };

  const wasPurchaseTracked = (orderId: string): boolean => {
    if (trackedPurchases.has(orderId)) return true;
    try {
      const stored = JSON.parse(sessionStorage.getItem(PURCHASE_STORAGE_KEY) || '[]');
      return Array.isArray(stored) && stored.includes(orderId);
    } catch {
      return false;
    }
  };

  const rememberPurchase = (orderId: string) => {
    trackedPurchases.add(orderId);
    try {
      const stored = JSON.parse(sessionStorage.getItem(PURCHASE_STORAGE_KEY) || '[]');
      const list = Array.isArray(stored) ? stored : [];
      list.push(orderId);
      sessionStorage.setItem(PURCHASE_STORAGE_KEY, JSON.stringify(list.slice(-20)));
    } catch {
      /* sessionStorage unavailable: in-memory guard still applies */
    }
  };

  /** Call ONLY after the backend order creation succeeded. */
  const purchase = (orderId: string | number, value: number, products: TrackableProduct[]) => {
    if (!canTrack()) return;
    const transactionId = String(orderId ?? '');
    if (!transactionId || wasPurchaseTracked(transactionId)) return;
    rememberPurchase(transactionId);

    const total = Number(value) || 0;
    gtag('event', 'purchase', {
      transaction_id: transactionId,
      value: total,
      currency: CURRENCY,
      items: products.map((p) => buildItem(p))
    });

    if (gadsId && gadsPurchaseLabel) {
      gtag('event', 'conversion', {
        send_to: `${gadsId}/${gadsPurchaseLabel}`,
        value: total,
        currency: CURRENCY,
        transaction_id: transactionId
      });
    }
  };

  /** Stores the last-touch UTM / click-id values (first-party, used for order attribution). */
  const captureAttribution = () => {
    if (!import.meta.client) return;
    try {
      const params = new URLSearchParams(window.location.search);
      const found: Record<string, string> = {};
      for (const key of ATTRIBUTION_KEYS) {
        const val = params.get(key);
        if (val) found[key] = val.slice(0, 300);
      }
      if (Object.keys(found).length) {
        found.landing_page = window.location.pathname;
        localStorage.setItem(ATTRIBUTION_STORAGE_KEY, JSON.stringify(found));
      }
    } catch {
      /* storage unavailable */
    }
  };

  const getAttribution = (): Record<string, string> | null => {
    if (!import.meta.client) return null;
    try {
      const raw = localStorage.getItem(ATTRIBUTION_STORAGE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  };

  return {
    enabled,
    init,
    pageView,
    viewItem,
    addToCart,
    removeFromCart,
    beginCheckout,
    purchase,
    captureAttribution,
    getAttribution
  };
}

