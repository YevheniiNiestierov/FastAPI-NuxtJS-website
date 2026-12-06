<template>
  <div class="store-wrapper">
    <div class="store-container">
      <header class="store-header">
        <!-- H1 for SEO; visually hidden so the logo remains the visual header -->
        <h1 class="visually-hidden">Натуральна косметика та мило Natur Savon</h1>

        <nav class="header-nav">
          <NuxtLink to="/about" class="nav-link">Про нас</NuxtLink>
          <NuxtLink to="/contract" class="nav-link">Публічний договір</NuxtLink>
        </nav>
        <NuxtLink v-if="isAdmin" to="/manager" class="admin-link">Панель менеджера</NuxtLink>
      </header>

      <section class="brand-section">
        <img
          src="/natur_savon_logo_250.webp"
          srcset="/natur_savon_logo_250.webp 250w, /natur_savon_logo_360.webp 360w, /natur_savon_logo_500.webp 500w"
          sizes="(max-width: 768px) 180px, 250px"
          alt="Natur Savon Logo - Натуральне мило"
          width="250"
          height="250"
          fetchpriority="high"
          decoding="async"
          class="brand-image"
        >
        <p class="brand-tagline">Сімейна майстерня натурального мила</p>
      </section>

      <main class="main-content">
        <!-- H2 for section hierarchy; visually hidden -->
        <h2 class="visually-hidden">Каталог товарів</h2>

        <!-- Hero banners: not rendered at all when there are no active banners -->
        <section v-if="banners.length" class="banner-section">
          <BannerCarousel :banners="banners" />
        </section>

        <section class="type-filter">
          <button
            class="filter-btn"
            :class="{ active: selectedType === null }"
            @click="selectedType = null"
          >Всі</button>
          <button
            v-for="type in productTypes"
            :key="type"
            class="filter-btn"
            :class="{ active: selectedType === type }"
            @click="selectedType = type"
          >{{ type }}</button>
        </section>

        <section class="products-section">
          <div class="product-grid">
            <div v-for="(product, idx) in filteredProducts" :key="product.id" class="product-card" @mouseenter="product.hovered = true">
              <div class="image-container">
                <NuxtLink :to="`/products/${product.slug || product.id}`" class="image-link">
                  <img
                    v-if="product.imageUrl"
                    :src="product.imageUrl"
                    :alt="product.title"
                    :loading="idx < 4 ? 'eager' : 'lazy'"
                    :fetchpriority="idx < 4 ? 'high' : 'auto'"
                    decoding="async"
                    class="product-image product-image--base"
                  />
                  <img
                    v-if="product.hoverImageUrl && product.hovered"
                    :src="product.hoverImageUrl"
                    :alt="product.title"
                    loading="lazy"
                    decoding="async"
                    class="product-image product-image--hover"
                  />
                </NuxtLink>
              </div>
              <div class="product-info">
                <h3 class="product-title">{{ product.title }}</h3>
                <p class="product-description">{{ product.description }}</p>

                <div class="product-meta">
                  <span class="product-weight">{{ product.weight }} г.</span>
                  <span class="product-price">{{ product.price }} ₴</span>
                </div>

                <div class="product-actions">
                  <div class="quantity-controls">
                    <div class="qty-controls">
                      <button type="button" class="qty-btn" @click="product.quantity = Math.max(1, product.quantity - 1)">−</button>
                      <input type="number" v-model.number="product.quantity" min="1" class="quantity-input" />
                      <button type="button" class="qty-btn" @click="product.quantity++">+</button>
                    </div>
                  </div>
                  <button @click="addItemToCart(product)" class="btn-primary">
                    Додати
                  </button>
                </div>
                <NuxtLink :to="`/products/${product.slug || product.id}`" class="details-link">Детальніше про товар</NuxtLink>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>

    <div class="cart-wrapper">
      <theCart />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRuntimeConfig, useState } from '#app';

const products = ref([]);
const productTypes = ref([]);
const selectedType = ref(null);
const sessionID = ref(null);
const isAdmin = ref(false);

// Use shared state for cart
const productsInCart = useState('productsInCart', () => []);
const totalPrice = useState('totalPrice', () => 0);

if (import.meta.client) {
  sessionID.value = localStorage.getItem('sessionID') || crypto.randomUUID();
  if (!localStorage.getItem('sessionID')) {
    localStorage.setItem('sessionID', sessionID.value);
  }
}

const config = useRuntimeConfig();

// Card column is 280px..~380px wide (1200px max container, auto-fill grid); full width on phones.
const CARD_IMAGE_SIZES = '(max-width: 600px) 100vw, 380px';
const filteredProducts = computed(() => {
  if (!selectedType.value) return products.value;
  return products.value.filter(p => p.product_type === selectedType.value);
});

// Catalog data is loaded during SSR (useAsyncData) so it is present in the raw HTML.
// The payload is reused on the client, so there is no second request on hydration.
const apiBase = useApiBase();

const { data: catalogData } = await useAsyncData('catalog', async () => {
  const [types, list] = await Promise.all([
    $fetch(`${apiBase}/product/types/`).catch(() => ({ types: [] })),
    $fetch(`${apiBase}/product/products`).catch(() => [])
  ]);
  return { types: types.types ?? [], products: list ?? [] };
});

productTypes.value = catalogData.value?.types ?? [];
const { data: bannersData } = await useAsyncData('banners', () =>
  $fetch(`${apiBase}/banners/`).catch(() => [])
);
const banners = computed(() => (Array.isArray(bannersData.value) ? bannersData.value : []));
products.value = (catalogData.value?.products ?? []).map(product => {
  const images = product.images ?? [];
  return {
    ...product,
    quantity: 1,
    hovered: false,
    imageUrl: images[0]?.cdn_url ?? '',
    hoverImageUrl: images[1]?.cdn_url ?? null,
    imageKeys: images.map(img => img.key),
  };
});

usePageSeo({
  title: 'Natur Savon — натуральне мило та косметика ручної роботи | Купити в Україні',
  description:
    'Купити натуральне мило та косметику ручної роботи від Natur Savon. Склад без шкідливих добавок, доставка по Україні, ціни в гривнях.',
  image: products.value[0]?.imageUrl || undefined
});

// ItemList of the catalog for crawlers / LLMs
useHead(() => ({
  link: [
    { rel: 'preconnect', href: 'https://fonts.googleapis.com' },
    { rel: 'preconnect', href: 'https://fonts.gstatic.com', crossorigin: '' },
    {
      rel: 'stylesheet',
      href: 'https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&display=swap'
    }
  ],
  script: [
    {
      key: 'ld-catalog',
      type: 'application/ld+json',
      innerHTML: JSON.stringify({
        '@context': 'https://schema.org',
        '@type': 'ItemList',
        name: 'Каталог Natur Savon',
        itemListElement: products.value.map((p, i) => ({
          '@type': 'ListItem',
          position: i + 1,
          url: `${config.public.siteUrl}/products/${p.slug || p.id}`,
          name: p.title
        }))
      })
    }
  ]
}));

const addItemToCart = async (product) => {
  try {
    await $fetch(`${apiBase}/cart/add/${product.id}`, {
      method: 'POST',
      headers: { 'Session-ID': sessionID.value },
      params: { quantity: product.quantity }
    });
    await fetchProductsAndTotalSum();
    alert(`Товар "${product.title}" додано до кошика!`);
  } catch (error) {
    console.error('Error adding product:', error);
  }
};

const fetchProductsAndTotalSum = async () => {
  if (!sessionID.value) return;
  try {
    const data = await $fetch(`${apiBase}/cart/cart-products-and_total-price`, {
      headers: { 'Session-ID': sessionID.value }
    });
    if (data) {
      if (Array.isArray(data)) {
        productsInCart.value = data[0] || [];
        totalPrice.value = data[1] || 0;
      } else {
        productsInCart.value = data.products || [];
        totalPrice.value = data.total_sum || 0;
      }
    }
  } catch (error) {
    console.error('Error fetching cart:', error);
  }
};

const refreshIsAdmin = () => {
  try {
    const token = localStorage.getItem('access_token');
    if (!token) {
      isAdmin.value = false;
      return;
    }
    const payload = JSON.parse(atob(token.split('.')[1]));
    isAdmin.value = !!payload.is_admin;
  } catch {
    isAdmin.value = false;
  }
};

onMounted(async () => {
  refreshIsAdmin();
  // Catalog is already server-rendered; only per-visitor state (cart) is client-only.
  await fetchProductsAndTotalSum();
});


// React if token changes in another tab (browser only)
onMounted(() => {
  window.addEventListener('storage', refreshIsAdmin);
});
onUnmounted(() => {
  if (import.meta.client) window.removeEventListener('storage', refreshIsAdmin);
});
</script>

<style scoped>
.store-wrapper {
  font-family: 'Inter', -apple-system, sans-serif;
  background-color: transparent;
  min-height: 100vh;
  padding: 32px 20px;
  color: #1e293b;
}

.store-container {
  max-width: 1248px;
  margin: 0 auto;
  background-color: #ffffff;
  border-radius: 20px;
  padding: 28px 32px 44px;
  box-shadow: 0 4px 20px rgba(15, 23, 42, 0.08);
  box-sizing: border-box;
}

.store-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  max-width: 1200px;
  margin: 0 auto 24px;
}

.visually-hidden {
  position: absolute !important;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

.header-nav {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.nav-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 8px 18px;
  border: 2px solid #753BBD;
  border-radius: 24px;
  background: #ffffff;
  color: #753BBD;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.9rem;
  line-height: 1.25;
  transition: background 0.18s, color 0.18s;
}

.nav-link:hover {
  background: #753BBD;
  color: #ffffff;
  text-decoration: none;
}

.admin-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 8px 18px;
  border: 2px solid #753BBD;
  border-radius: 24px;
  background: #753BBD;
  color: #ffffff;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.9rem;
  line-height: 1.25;
  transition: background 0.18s, border-color 0.18s;
}

.admin-link:hover {
  background: #984ABD;
  border-color: #984ABD;
}

/* Brand Logo & Tagline */
.brand-section {
  max-width: 1200px;
  margin: 0 auto 32px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  background: #ffffff;
}

.brand-image {
  width: 220px;
  max-width: 100%;
  height: auto;
  object-fit: contain;
}

.brand-tagline {
  margin: 10px 0 0;
  font-family: 'Caveat', cursive;
  font-size: 2.2rem;
  font-weight: 600;
  color: #753BBD;
  letter-spacing: 0.01em;
  line-height: 1.2;
}

/* Layout Grid */
.main-content {
  max-width: 1200px;
  margin: 0 auto;
  background: #ffffff;
}

.banner-section {
  background: #ffffff;
  margin-bottom: 28px;
}

/* Type filter bar */
.type-filter {
  max-width: 1200px;
  margin: 0 auto 28px;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.filter-btn {
  flex: 1 1 auto;
  min-width: 0;
  max-width: 200px;
  box-sizing: border-box;
  padding: 8px 12px;
  border: 2px solid #753BBD;
  border-radius: 24px;
  background: #ffffff;
  color: #753BBD;
  font-weight: 600;
  font-size: 0.9rem;
  line-height: 1.25;
  cursor: pointer;
  text-align: center;
  white-space: normal;
  overflow-wrap: anywhere;
  word-break: break-word;
  transition: background 0.18s, color 0.18s;
}

.filter-btn:hover,
.filter-btn.active {
  background: #753BBD;
  color: #ffffff;
}

/* Product Cards */
.products-section {
  background: #ffffff;
}

.product-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
}

.product-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.07);
  transition: transform 0.2s, box-shadow 0.2s;
  display: flex;
  flex-direction: column;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

.image-container {
  width: 100%;
  height: 200px;
  background: #f1f5f9;
  position: relative;
}

.image-link {
  display: block;
  width: 100%;
  height: 100%;
  cursor: pointer;
  position: relative;
}

.product-image {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-image--base {
  opacity: 1;
}

.product-image--hover {
  opacity: 0;
}

.product-card:hover .product-image--base {
  opacity: 0;
}

.product-card:hover .product-image--hover {
  opacity: 1;
}

.product-info {
  padding: 20px;
  flex-grow: 1;
  display: flex;
  flex-direction: column;
}

.product-title {
  font-size: 1.25rem;
  margin: 0 0 8px;
  font-weight: 700;
}

.product-description {
  color: #64748b;
  font-size: 0.9rem;
  margin-bottom: 20px;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
  margin-bottom: 15px;
}

.product-price {
  font-weight: 800;
  font-size: 1.2rem;
  color: #0f172a;
}

.product-weight {
  font-size: 0.85rem;
  color: #94a3b8;
}

/* Actions */
.product-actions {
  display: flex;
  gap: 10px;
}

/* Quantity Controls */
.qty-controls {
  display: flex;
  align-items: center;
  border: 1px solid #ddd;
  border-radius: 4px;
  width: fit-content;
  overflow: hidden;
}

.qty-btn {
  background: #f5f5f5;
  border: none;
  width: 38px;
  height: 42px;
  font-size: 1.2rem;
  cursor: pointer;
  color: #555;
  transition: background 0.2s;
}

.qty-btn:hover {
  background: #e8e8e8;
}

.quantity-input {
  width: 56px;
  height: 42px;
  padding: 0;
  font-size: 1rem;
  border: none;
  border-left: 1px solid #ddd;
  border-right: 1px solid #ddd;
  text-align: center;
  box-sizing: border-box;
  -moz-appearance: textfield;
}

.quantity-input::-webkit-outer-spin-button,
.quantity-input::-webkit-inner-spin-button {
  -webkit-appearance: none;
  margin: 0;
}

.btn-primary {
  flex-grow: 1;
  background: #753BBD;
  color: #ffffff;
  border: none;
  padding: 10px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #984ABD;
}

.details-link {
  display: block;
  text-align: center;
  margin-top: 15px;
  font-size: 0.8rem;
  color: #94a3b8;
  text-decoration: none;
}

/* Cart Styles */
.cart-wrapper {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 1000;
  max-width: 350px;
  width: 100%;
}

@media (max-width: 768px) {
  .store-wrapper {
    padding: 16px 12px;
  }

  .store-container {
    padding: 20px 16px 32px;
    border-radius: 16px;
  }

  .store-header {
    justify-content: center;
    margin-bottom: 20px;
  }

  .header-nav {
    justify-content: center;
    gap: 8px;
  }

  .nav-link,
  .admin-link {
    padding: 7px 14px;
    font-size: 0.85rem;
  }

  .brand-section {
    margin-bottom: 24px;
  }

  .brand-image {
    width: 170px;
  }

.brand-tagline {
    font-size: 1.65rem;
  }

  .type-filter {
    gap: 8px;
  }

  .filter-btn {
    flex: 1 1 calc(50% - 8px);
    max-width: none;
    padding: 8px 10px;
    font-size: 0.85rem;
  }

  .cart-wrapper {
    position: static;
    max-width: none;
    margin-top: 24px;
  }
}
</style>
