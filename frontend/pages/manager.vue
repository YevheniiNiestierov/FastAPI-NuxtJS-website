<template>
  <div class="manager-page">
    <header class="page-header">
      <NuxtLink to="/" class="back-link">← Повернутись до магазину</NuxtLink>
      <h1 class="page-title">Панель менеджера</h1>
    </header>

    <div class="manager-grid">
      <!-- Create Product -->
      <section class="card">
        <h2 class="card-title">Створити продукт</h2>
        <form @submit.prevent="createProduct" class="product-form">

          <div class="form-group">
            <label for="title">Назва:</label>
            <input type="text" id="title" v-model="product.title" required placeholder="Введіть назву продукту" />
          </div>

          <div class="form-group">
            <label for="description">Опис:</label>
            <textarea id="description" v-model="product.description" required placeholder="Введіть опис продукту"></textarea>
          </div>

          <div class="form-group">
            <label for="instructions">Інструкція (необов'язково):</label>
            <textarea id="instructions" v-model="product.instructions" placeholder="Введіть інструкцію"></textarea>
          </div>

          <div class="form-group">
            <label for="ingredients">Склад / Інгредієнти (необов'язково):</label>
            <textarea id="ingredients" v-model="product.ingredients" placeholder="Введіть склад продукту"></textarea>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="price">Ціна (грн):</label>
              <input type="number" id="price" v-model.number="product.price" required placeholder="0" />
            </div>
            <div class="form-group">
              <label for="weight">Вага (г):</label>
              <input type="number" id="weight" v-model.number="product.weight" required placeholder="0" />
            </div>
          </div>

          <div class="form-group">
            <label for="flavour">Аромат:</label>
            <select id="flavour" v-model="product.flavour" required>
              <option value="" disabled>Оберіть аромат</option>
              <option v-for="(flavour, index) in flavours" :key="index" :value="flavour">{{ flavour }}</option>
            </select>
            <div class="add-option-row">
              <input type="text" v-model="newFlavour" placeholder="Додати новий аромат…" />
              <button type="button" @click="addFlavour" :disabled="!newFlavour.trim()">+ Додати</button>
            </div>
          </div>

          <div class="form-group">
            <label for="type">Тип:</label>
            <select id="type" v-model="product.product_type" required>
              <option value="" disabled>Оберіть тип</option>
              <option v-for="(type, index) in types" :key="index" :value="type">{{ type }}</option>
            </select>
            <div class="add-option-row">
              <input type="text" v-model="newType" placeholder="Додати новий тип…" />
              <button type="button" @click="addType" :disabled="!newType.trim()">+ Додати</button>
            </div>
          </div>

          <div v-if="product.product_type === BUNDLE_TYPE" class="bundle-editor">
            <label class="section-label">Що входить у набір</label>
            <div class="add-option-row">
              <select v-model="createBundleSelect">
                <option value="" disabled>Оберіть товар</option>
                <option v-for="p in createSelectableItems" :key="p.id" :value="p.id">{{ p.title }}</option>
              </select>
              <input type="number" min="1" v-model.number="createBundleQty" class="bundle-qty-input" />
              <button type="button" @click="addCreateBundleItem" :disabled="!createBundleSelect">+ Додати</button>
            </div>
            <ul class="bundle-list" v-if="product.bundle_items.length">
              <li v-for="(item, idx) in product.bundle_items" :key="item.product_id" class="bundle-row">
                <span class="bundle-row-title">{{ item.title }}</span>
                <span class="bundle-qty">
                  <button type="button" @click="changeBundleQty(item, -1)" :disabled="item.quantity <= 1">-</button>
                  <input type="number" min="1" v-model.number="item.quantity" @change="normalizeBundleQty(item)" />
                  <button type="button" @click="changeBundleQty(item, 1)">+</button>
                </span>
                <button type="button" class="bundle-remove" @click="removeBundleItem(product, idx)">✕</button>
              </li>
            </ul>
          </div>

          <div class="characteristics-editor">
          <label class="section-label">Характеристики:</label>

          <div class="form-row">
            <div class="form-group">
              <label>Вид:</label>
              <input type="text" v-model="product.characteristics['Вид']" placeholder="Напр. Натуральне мило" />
            </div>
            <div class="form-group">
              <label>Вага (текст):</label>
              <input type="text" v-model="product.characteristics['Вага']" placeholder="Напр. 100 г" />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>Форма:</label>
              <input type="text" v-model="product.characteristics['Форма']" placeholder="Напр. Прямокутна" />
            </div>
            <div class="form-group">
              <label>Запах:</label>
              <input type="text" v-model="product.characteristics['Запах']" placeholder="Напр. Лаванда" />
            </div>
          </div>

          <!-- Призначення (Multiple) -->
          <div class="form-group">
            <label>Призначення (можна декілька):</label>
            <div class="chips-container" v-if="product.characteristics['Призначення']?.length">
              <span v-for="(item, idx) in product.characteristics['Призначення']" :key="idx" class="chip">
                {{ item }}
                <button type="button" @click="removeChip(product.characteristics, 'Призначення', idx)">✕</button>
              </span>
            </div>
            <div class="add-option-row">
              <input
                type="text"
                v-model="newPurpose"
                @keydown.enter.prevent="addChip(product.characteristics, 'Призначення', newPurpose); newPurpose = ''"
                placeholder="Додати призначення (Enter)..."
              />
              <button type="button" @click="addChip(product.characteristics, 'Призначення', newPurpose); newPurpose = ''">+ Додати</button>
            </div>
          </div>

          <!-- Тип шкіри (Multiple) -->
          <div class="form-group">
            <label>Тип шкіри (можна декілька):</label>
            <div class="chips-container" v-if="product.characteristics['Тип шкіри']?.length">
              <span v-for="(item, idx) in product.characteristics['Тип шкіри']" :key="idx" class="chip">
                {{ item }}
                <button type="button" @click="removeChip(product.characteristics, 'Тип шкіри', idx)">✕</button>
              </span>
            </div>
            <div class="add-option-row">
              <input
                type="text"
                v-model="newSkinType"
                @keydown.enter.prevent="addChip(product.characteristics, 'Тип шкіри', newSkinType); newSkinType = ''"
                placeholder="Додати тип шкіри (Enter)..."
              />
              <button type="button" @click="addChip(product.characteristics, 'Тип шкіри', newSkinType); newSkinType = ''">+ Додати</button>
            </div>
          </div>
        </div>

          <div class="form-group image-upload-section">
            <label>Зображення (у порядку відображення):</label>
            <input type="file" multiple accept="image/jpeg,image/png,image/heic" @change="onFilesSelected" />
            <div v-if="selectedFiles.length" class="image-preview-list">
              <div v-for="(item, index) in selectedFiles" :key="item.id" class="image-preview-item">
                <span class="order-badge">{{ index + 1 }}</span>
                <img :src="item.preview" class="preview-thumb" :alt="item.file.name" />
                <span class="file-name">{{ item.file.name }}</span>
                <div class="reorder-buttons">
                  <button type="button" :disabled="index === 0" @click="moveUp(index)">▲</button>
                  <button type="button" :disabled="index === selectedFiles.length - 1" @click="moveDown(index)">▼</button>
                </div>
                <button type="button" class="remove-btn" @click="removeFile(index)">✕</button>
              </div>
            </div>
            <p v-if="uploadStatus" class="upload-status">{{ uploadStatus }}</p>
          </div>

          <button type="submit" class="btn-primary">✓ Створити продукт</button>
        </form>
      </section>

      <!-- Product List -->
      <section class="card">
        <h2 class="card-title">Усі продукти</h2>
        <ul class="product-list">
          <li v-for="p in products" :key="p.id" class="product-list-item">
            <div class="product-info">
              <span class="product-name">{{ p.title }}</span>
              <span class="product-price">{{ p.price }} грн.</span>
            </div>
            <div class="product-actions">
              <button @click="startEdit(p)" class="btn-edit">✎ Редагувати</button>
              <button @click="confirmDelete(p)" class="btn-delete">✕ Видалити</button>
            </div>
          </li>
        </ul>
        <p v-if="!products.length" class="empty-list">Продуктів ще немає.</p>
      </section>
    </div>

    <!-- Banners -->
    <section class="card banners-card">
      <h2 class="card-title">Банери</h2>
      <button type="button" class="btn-primary" @click="startBannerCreate">+ Додати банер</button>
      <ul class="banner-admin-list">
        <li v-for="(b, index) in banners" :key="b.id" class="banner-admin-item" :class="{ inactive: !b.is_active }">
          <div class="banner-admin-thumb">
            <img v-if="b.image_url" :src="imageWithWidth(b.image_url, 200)" :alt="b.display_title" />
            <span v-else class="banner-no-image">Немає зображення</span>
          </div>
          <div class="banner-admin-info">
            <span class="banner-kind">{{ b.is_custom_image ? 'Кастомний банер' : 'Фото товару' }}</span>
            <span class="product-name">{{ b.display_title }}</span>
            <span class="product-price">{{ b.product_title }} · {{ b.product_price }} грн.</span>
            <span v-if="b.custom_subtitle" class="banner-subtitle-preview">{{ b.custom_subtitle }}</span>
          </div>
          <label class="banner-toggle">
            <input type="checkbox" :checked="b.is_active" @change="toggleBanner(b)" />
            <span>{{ b.is_active ? 'Активний' : 'Неактивний' }}</span>
          </label>
          <div class="reorder-buttons">
            <button type="button" :disabled="index === 0" @click="moveBanner(index, -1)" aria-label="Вгору">▲</button>
            <button type="button" :disabled="index === banners.length - 1" @click="moveBanner(index, 1)" aria-label="Вниз">▼</button>
          </div>
          <div class="product-actions">
            <button type="button" @click="startBannerEdit(b)" class="btn-edit">✎ Редагувати</button>
            <button type="button" @click="deletingBanner = b" class="btn-delete">✕ Видалити</button>
          </div>
        </li>
      </ul>
      <p v-if="!banners.length" class="empty-list">Банерів ще немає.</p>
      <p v-if="bannerStatus" class="upload-status">{{ bannerStatus }}</p>
    </section>

    <!-- Banner Add / Edit Modal -->
    <div v-if="bannerForm" class="modal-overlay" @click.self="cancelBannerForm">
      <div class="modal">
        <h2>{{ bannerForm.id ? 'Редагувати банер' : 'Додати банер' }}</h2>
        <form @submit.prevent="saveBanner" class="product-form">
          <div class="form-group">
            <label for="banner-product-search">Товар:</label>
            <input
              id="banner-product-search"
              type="text"
              v-model="bannerProductQuery"
              placeholder="Пошук товару за назвою…"
              autocomplete="off"
            />
            <ul class="banner-product-picker">
              <li
                v-for="p in bannerProductOptions"
                :key="p.id"
                :class="{ selected: p.id === bannerForm.product_id }"
                @click="bannerForm.product_id = p.id"
              >
                {{ p.title }} <span class="product-price">{{ p.price }} грн.</span>
              </li>
              <li v-if="!bannerProductOptions.length" class="empty-list">Нічого не знайдено.</li>
            </ul>
            <p v-if="selectedBannerProduct" class="upload-status">Обрано: {{ selectedBannerProduct.title }}</p>
          </div>

          <div class="form-group">
            <label for="banner-title">Заголовок банера:</label>
            <input id="banner-title" type="text" v-model="bannerForm.custom_title" placeholder="За замовчуванням — назва товару" />
          </div>
          <div class="form-group">
            <label for="banner-subtitle">Підзаголовок:</label>
            <input id="banner-subtitle" type="text" v-model="bannerForm.custom_subtitle" placeholder="Необов'язково" />
          </div>

          <div class="form-group image-upload-section">
            <label>Кастомне зображення банера (необов'язково):</label>
            <p class="banner-hint">Рекомендований розмір — 1600×600 px. Без кастомного зображення буде використано перше фото товару.</p>
            <div v-if="bannerPreviewUrl" class="banner-form-preview">
              <img :src="bannerPreviewUrl" alt="Банер" />
            </div>
            <input type="file" accept="image/jpeg,image/png,image/heic,image/webp" @change="onBannerFileSelected" />
            <button
              v-if="bannerForm.custom_image_key || bannerForm.newFile"
              type="button"
              class="btn-delete"
              style="align-self:flex-start"
              @click="removeBannerImage"
            >Видалити кастомне зображення</button>
          </div>

          <label class="banner-toggle">
            <input type="checkbox" v-model="bannerForm.is_active" />
            <span>Активний</span>
          </label>

          <div class="modal-actions">
            <button type="submit" class="btn-primary" :disabled="bannerSaving || !bannerForm.product_id">✓ Зберегти</button>
            <button type="button" class="btn-secondary" @click="cancelBannerForm">Скасувати</button>
          </div>
          <p v-if="bannerFormStatus" class="upload-status">{{ bannerFormStatus }}</p>
        </form>
      </div>
    </div>

    <!-- Banner Delete Confirmation -->
    <div v-if="deletingBanner" class="modal-overlay" @click.self="deletingBanner = null">
      <div class="modal modal-sm">
        <h2>Видалити банер</h2>
        <p>Ви впевнені, що хочете видалити банер <strong>{{ deletingBanner.display_title }}</strong>?</p>
        <div class="modal-actions">
          <button class="btn-danger" @click="deleteBannerConfirmed">✕ Видалити</button>
          <button type="button" class="btn-secondary" @click="deletingBanner = null">Скасувати</button>
        </div>
      </div>
    </div>

    <!-- Edit Modal -->
    <div v-if="editingProduct" class="modal-overlay" @click.self="cancelEdit">
      <div class="modal">
        <h2>Редагувати продукт</h2>
        <form @submit.prevent="saveEdit" class="product-form">
          <div class="form-group">
            <label>Назва:</label>
            <input type="text" v-model="editingProduct.title" required />
          </div>
          <div class="form-group">
            <label>Опис:</label>
            <textarea v-model="editingProduct.description" required></textarea>
          </div>
          <div class="form-group">
            <label>Інструкція (необов'язково):</label>
            <textarea v-model="editingProduct.instructions"></textarea>
          </div>
          <div class="form-group">
            <label>Склад / Інгредієнти (необов'язково):</label>
            <textarea v-model="editingProduct.ingredients" placeholder="Введіть склад продукту"></textarea>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Ціна (грн):</label>
              <input type="number" v-model.number="editingProduct.price" required />
            </div>
            <div class="form-group">
              <label>Вага (г):</label>
              <input type="number" v-model.number="editingProduct.weight" required />
            </div>
          </div>
          <div class="form-group">
            <label>Аромат:</label>
            <select v-model="editingProduct.flavour" required>
              <option v-for="(f, i) in flavours" :key="i" :value="f">{{ f }}</option>
            </select>
          </div>
          <div class="form-group">
            <label>Тип:</label>
            <select v-model="editingProduct.product_type" required>
              <option v-for="(t, i) in types" :key="i" :value="t">{{ t }}</option>
            </select>
          </div>

          <div v-if="editingProduct.product_type === BUNDLE_TYPE" class="bundle-editor">
            <label class="section-label">Що входить у набір</label>
            <div class="add-option-row">
              <select v-model="editBundleSelect">
                <option value="" disabled>Оберіть товар</option>
                <option v-for="p in editSelectableItems" :key="p.id" :value="p.id">{{ p.title }}</option>
              </select>
              <input type="number" min="1" v-model.number="editBundleQty" class="bundle-qty-input" />
              <button type="button" @click="addEditBundleItem" :disabled="!editBundleSelect">+ Додати</button>
            </div>
            <ul class="bundle-list" v-if="editingProduct.bundle_items.length">
              <li v-for="(item, idx) in editingProduct.bundle_items" :key="item.product_id" class="bundle-row">
                <span class="bundle-row-title">{{ item.title }}</span>
                <span class="bundle-qty">
                  <button type="button" @click="changeBundleQty(item, -1)" :disabled="item.quantity <= 1">-</button>
                  <input type="number" min="1" v-model.number="item.quantity" @change="normalizeBundleQty(item)" />
                  <button type="button" @click="changeBundleQty(item, 1)">+</button>
                </span>
                <button type="button" class="bundle-remove" @click="removeBundleItem(editingProduct, idx)">✕</button>
              </li>
            </ul>
          </div>

                  <div class="characteristics-editor">
          <label class="section-label">Характеристики:</label>

          <div class="form-row">
            <div class="form-group">
              <label>Вид:</label>
              <input type="text" v-model="editingProduct.characteristics['Вид']" placeholder="Напр. Натуральне мило" />
            </div>
            <div class="form-group">
              <label>Вага (текст):</label>
              <input type="text" v-model="editingProduct.characteristics['Вага']" placeholder="Напр. 100 г" />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>Форма:</label>
              <input type="text" v-model="editingProduct.characteristics['Форма']" placeholder="Напр. Прямокутна" />
            </div>
            <div class="form-group">
              <label>Запах:</label>
              <input type="text" v-model="editingProduct.characteristics['Запах']" placeholder="Напр. Лаванда" />
            </div>
          </div>

          <!-- Призначення (Multiple) -->
          <div class="form-group">
            <label>Призначення (можна декілька):</label>
            <div class="chips-container" v-if="editingProduct.characteristics['Призначення']?.length">
              <span v-for="(item, idx) in editingProduct.characteristics['Призначення']" :key="idx" class="chip">
                {{ item }}
                <button type="button" @click="removeChip(editingProduct.characteristics, 'Призначення', idx)">✕</button>
              </span>
            </div>
            <div class="add-option-row">
              <input
                type="text"
                v-model="editNewPurpose"
                @keydown.enter.prevent="addChip(editingProduct.characteristics, 'Призначення', editNewPurpose); editNewPurpose = ''"
                placeholder="Додати призначення (Enter)..."
              />
              <button type="button" @click="addChip(editingProduct.characteristics, 'Призначення', editNewPurpose); editNewPurpose = ''">+ Додати</button>
            </div>
          </div>

          <!-- Тип шкіри (Multiple) -->
          <div class="form-group">
            <label>Тип шкіри (можна декілька):</label>
            <div class="chips-container" v-if="editingProduct.characteristics['Тип шкіри']?.length">
              <span v-for="(item, idx) in editingProduct.characteristics['Тип шкіри']" :key="idx" class="chip">
                {{ item }}
                <button type="button" @click="removeChip(editingProduct.characteristics, 'Тип шкіри', idx)">✕</button>
              </span>
            </div>
            <div class="add-option-row">
              <input
                type="text"
                v-model="editNewSkinType"
                @keydown.enter.prevent="addChip(editingProduct.characteristics, 'Тип шкіри', editNewSkinType); editNewSkinType = ''"
                placeholder="Додати тип шкіри (Enter)..."
              />
              <button type="button" @click="addChip(editingProduct.characteristics, 'Тип шкіри', editNewSkinType); editNewSkinType = ''">+ Додати</button>
            </div>
          </div>
        </div>

          <!-- Image management -->
          <div class="form-group image-upload-section">
            <label>Поточні зображення:</label>
            <div v-if="editImages.length" class="image-preview-list">
              <div v-for="(key, index) in editImages" :key="key" class="image-preview-item">
                <span class="order-badge">{{ index + 1 }}</span>
                <img
                  :src="`${config.public.cdnBase}/${encodeURIComponent(key + '.webp')}?w=200`"
                  class="preview-thumb"
                  :alt="key"
                />
                <span class="file-name">{{ key }}</span>
                <div class="reorder-buttons">
                  <button type="button" :disabled="index === 0" @click="moveEditExistingUp(index)">▲</button>
                  <button type="button" :disabled="index === editImages.length - 1" @click="moveEditExistingDown(index)">▼</button>
                </div>
                <button type="button" class="remove-btn" @click="removeEditExistingImage(key)">✕</button>
              </div>
            </div>
            <p v-else class="empty-list" style="padding:8px 0">Зображень немає.</p>

            <label style="margin-top:8px">Додати нові зображення:</label>
            <input type="file" multiple accept="image/jpeg,image/png,image/heic" @change="onEditFilesSelected" />
            <div v-if="editNewFiles.length" class="image-preview-list" style="margin-top:6px">
              <div v-for="(item, index) in editNewFiles" :key="item.id" class="image-preview-item">
                <span class="order-badge">{{ index + 1 }}</span>
                <img :src="item.preview" class="preview-thumb" :alt="item.file.name" />
                <span class="file-name">{{ item.file.name }}</span>
                <div class="reorder-buttons">
                  <button type="button" :disabled="index === 0" @click="moveEditUp(index)">▲</button>
                  <button type="button" :disabled="index === editNewFiles.length - 1" @click="moveEditDown(index)">▼</button>
                </div>
                <button type="button" class="remove-btn" @click="removeEditNewFile(index)">✕</button>
              </div>
            </div>
            <p v-if="editImageStatus" class="upload-status">{{ editImageStatus }}</p>
          </div>

          <div class="modal-actions">
            <button type="submit" class="btn-primary">✓ Зберегти</button>
            <button type="button" class="btn-secondary" @click="cancelEdit">Скасувати</button>
          </div>
          <p v-if="editStatus" class="upload-status">{{ editStatus }}</p>
        </form>
      </div>
    </div>

    <!-- Delete Confirmation Modal -->
    <div v-if="deletingProduct" class="modal-overlay" @click.self="cancelDelete">
      <div class="modal modal-sm">
        <h2>Видалити продукт</h2>
        <p>Ви впевнені, що хочете видалити <strong>{{ deletingProduct.title }}</strong>?</p>
        <div class="modal-actions">
          <button class="btn-danger" @click="confirmDeleteExecute">✕ Видалити</button>
          <button type="button" class="btn-secondary" @click="cancelDelete">Скасувати</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
usePageSeo({ title: 'Панель менеджера — Natur Savon', description: 'Панель менеджера Natur Savon.', noindex: true });
import { ref, computed, onMounted } from 'vue';
import { useFetch, useRuntimeConfig, navigateTo } from '#app';
import { imageWithWidth } from '~/utils/image';

const BUNDLE_TYPE = 'Подарунковий набір';

const config = useRuntimeConfig();

// Check if user is admin
const checkAdminAccess = async () => {
  if (!process.client) return;
  const storedToken = localStorage.getItem('access_token');
  if (!storedToken) {
    navigateTo('/login');
    return;
  }
  try {
    // JWT payload is base64url (uses - and _), atob() needs plain base64
    const b64 = storedToken.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
    const payload = JSON.parse(atob(b64.padEnd(Math.ceil(b64.length / 4) * 4, '=')));
    if (!payload.is_admin) throw new Error('Not admin');
    // Check expiry
    if (payload.exp && payload.exp * 1000 < Date.now()) throw new Error('Expired');
  } catch {
    localStorage.removeItem('access_token');
    navigateTo('/login?session=expired');
  }
};



const types = ref([]);
const flavours = ref([]);
const products = ref([]);
const newType = ref('');
const newFlavour = ref('');
const selectedFiles = ref([]); // [{ id, file, preview }]
const uploadStatus = ref('');
const editingProduct = ref(null);
const editStatus = ref('');
const deletingProduct = ref(null);

// Edit modal — image management
const editImages = ref([]);         // existing S3 keys (without extension), current order
const editImagesOriginal = ref([]); // original order to detect changes
const editNewFiles = ref([]);       // new files queued for upload
const editImageStatus = ref('');

const confirmDelete = (p) => { deletingProduct.value = p; };
const cancelDelete = () => { deletingProduct.value = null; };
const confirmDeleteExecute = async () => {
  const id = deletingProduct.value.id;
  deletingProduct.value = null;
  await deleteProduct(id);
};

const startEdit = async (p) => {
  const existingChars = p.characteristics || {};
  editBundleSelect.value = '';
  editBundleQty.value = 1;
  editingProduct.value = {
    ...p,
    bundle_items: (p.bundle_items || []).map(i => ({ product_id: i.product_id, title: i.title, quantity: i.quantity })),
    characteristics: {
      'Вид': existingChars['Вид'] || p.product_type || '',
      'Вага': existingChars['Вага'] || (p.weight ? `${p.weight} г` : ''),
      'Призначення': Array.isArray(existingChars['Призначення']) ? [...existingChars['Призначення']] : [],
      'Тип шкіри': Array.isArray(existingChars['Тип шкіри']) ? [...existingChars['Тип шкіри']] : [],
      'Форма': existingChars['Форма'] || '',
      'Запах': existingChars['Запах'] || p.flavour || ''
    }
  };
  editStatus.value = '';
  editImages.value = [];
  editNewFiles.value = [];
  editImageStatus.value = '';
  try {
    // Gallery now returns: [{ key: string, cdn_url: string }, ...]
    const items = await $fetch(`${config.public.apiBase}/image/images/gallery/${encodeURIComponent(p.title)}`);
    editImages.value = items.map(i => i.key); // base keys (without ext) used for delete/reorder
    editImagesOriginal.value = [...editImages.value];
  } catch (e) {
    console.error('Failed to load images', e);
  }
};

const cancelEdit = () => {
  editNewFiles.value.forEach(f => URL.revokeObjectURL(f.preview));
  editingProduct.value = null;
  editStatus.value = '';
  editImages.value = [];
  editImagesOriginal.value = [];
  editNewFiles.value = [];
  editImageStatus.value = '';
};

const saveEdit = async () => {
  try {
    const { id, ...fields } = editingProduct.value;
    const oldTitle = products.value.find(p => p.id === id)?.title;
    await $fetch(`${config.public.apiBase}/product/products/${id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ ...fields, bundle_items: serializeBundleItems(fields) })
    });
    // Backend renamed the S3 images to the new title: keep local keys in sync
    if (oldTitle && oldTitle !== fields.title) {
      const rekey = (k) => k.startsWith(`${oldTitle}_`) ? `${fields.title}_${k.slice(oldTitle.length + 1)}` : k;
      editImages.value = editImages.value.map(rekey);
      editImagesOriginal.value = editImagesOriginal.value.map(rekey);
    }
    // Reorder existing images if order changed
    const orderChanged = editImages.value.length !== editImagesOriginal.value.length ||
      editImages.value.some((k, i) => k !== editImagesOriginal.value[i]);
    if (orderChanged && editImages.value.length > 0) {
      await reorderEditImages();
    }
    await uploadEditImages(editingProduct.value.title);
    editStatus.value = '✓ Saved!';
    await getProducts();
    setTimeout(() => {
      editNewFiles.value.forEach(f => URL.revokeObjectURL(f.preview));
      editingProduct.value = null;
      editStatus.value = '';
      editImages.value = [];
      editImagesOriginal.value = [];
      editNewFiles.value = [];
      editImageStatus.value = '';
    }, 800);
  } catch (error) {
    if (!handleAuthError(error)) {
      console.error('Error updating product:', error);
      editStatus.value = '✗ Failed to save.';
    }
  }
};

let fileIdCounter = 0;

const onFilesSelected = (event) => {
  const files = Array.from(event.target.files);
  for (const file of files) {
    selectedFiles.value.push({
      id: ++fileIdCounter,
      file,
      preview: URL.createObjectURL(file)
    });
  }
  // Reset input so same files can be re-added if needed
  event.target.value = '';
};

const moveUp = (index) => {
  if (index === 0) return;
  const arr = selectedFiles.value;
  [arr[index - 1], arr[index]] = [arr[index], arr[index - 1]];
};

const moveDown = (index) => {
  const arr = selectedFiles.value;
  if (index === arr.length - 1) return;
  [arr[index], arr[index + 1]] = [arr[index + 1], arr[index]];
};

const removeFile = (index) => {
  URL.revokeObjectURL(selectedFiles.value[index].preview);
  selectedFiles.value.splice(index, 1);
};

const getPreSignedUrl = async (file, filename) => {
  try {
    // NOTE: param name must match FastAPI's snake_case parameter: content_type
    const data = await $fetch(`${config.public.apiBase}/image/images/upload`, {
      params: { filename, content_type: file.type }
    });
    return data;
  } catch (error) {
    console.error('Error getting pre-signed URL:', error);
    throw error;
  }
};

const defaultCharacteristics = () => ({
  'Вид': '',
  'Вага': '',
  'Призначення': [],
  'Тип шкіри': [],
  'Форма': '',
  'Запах': ''
});

// Update product ref initialization:
const product = ref({
  product_type: '',
  title: '',
  description: '',
  instructions: '',
  ingredients: '',
  characteristics: defaultCharacteristics(),
  price: null,
  flavour: '',
  weight: null,
  bundle_items: []
});

// Bundle ("Подарунковий набір") contents editor
const createBundleSelect = ref('');
const createBundleQty = ref(1);
const editBundleSelect = ref('');
const editBundleQty = ref(1);

const createSelectableItems = computed(() =>
  products.value.filter(p => p.product_type !== BUNDLE_TYPE)
);
const editSelectableItems = computed(() =>
  products.value.filter(p => p.product_type !== BUNDLE_TYPE && p.id !== editingProduct.value?.id)
);

const serializeBundleItems = (target) =>
  target.product_type === BUNDLE_TYPE
    ? (target.bundle_items || []).map(i => ({ product_id: i.product_id, quantity: Math.max(1, Number(i.quantity) || 1) }))
    : [];

const addBundleItem = (target, selectedId, qty, available) => {
  if (!selectedId) return;
  const amount = Math.max(1, Number(qty) || 1);
  if (!Array.isArray(target.bundle_items)) target.bundle_items = [];
  const existing = target.bundle_items.find(i => i.product_id === selectedId);
  if (existing) {
    existing.quantity = Math.max(1, Number(existing.quantity) || 1) + amount;
    return;
  }
  const found = available.find(p => p.id === selectedId);
  if (!found) return;
  target.bundle_items.push({ product_id: found.id, title: found.title, quantity: amount });
};

const changeBundleQty = (item, delta) => {
  item.quantity = Math.max(1, (Number(item.quantity) || 1) + delta);
};

const normalizeBundleQty = (item) => {
  item.quantity = Math.max(1, Math.floor(Number(item.quantity)) || 1);
};

const removeBundleItem = (target, index) => {
  target.bundle_items.splice(index, 1);
};

const addCreateBundleItem = () => {
  addBundleItem(product.value, createBundleSelect.value, createBundleQty.value, createSelectableItems.value);
  createBundleSelect.value = '';
  createBundleQty.value = 1;
};

const addEditBundleItem = () => {
  addBundleItem(editingProduct.value, editBundleSelect.value, editBundleQty.value, editSelectableItems.value);
  editBundleSelect.value = '';
  editBundleQty.value = 1;
};

// Temporary inputs for multi-value chips (Create & Edit)
const newPurpose = ref('');
const newSkinType = ref('');
const editNewPurpose = ref('');
const editNewSkinType = ref('');

const addChip = (targetObj, key, value) => {
  const val = (value ?? '').trim();
  if (!val) return;
  if (!Array.isArray(targetObj[key])) targetObj[key] = [];
  if (!targetObj[key].includes(val)) targetObj[key].push(val);
};

const removeChip = (targetObj, key, index) => {
  targetObj[key].splice(index, 1);
};

/**
 * Downscale image to maxDimension (preserving aspect ratio) and compress to WebP.
 * Falls back to the original file if the browser cannot process it.
 */
const convertToWebP = (file, maxDimension = 1200, quality = 0.80) => new Promise((resolve) => {
  const img = new Image();
  const objectUrl = URL.createObjectURL(file);

  img.onload = () => {
    let width = img.naturalWidth;
    let height = img.naturalHeight;

    if (width > maxDimension || height > maxDimension) {
      const scale = Math.min(maxDimension / width, maxDimension / height);
      width = Math.round(width * scale);
      height = Math.round(height * scale);
    }

    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;

    const ctx = canvas.getContext('2d');
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(img, 0, 0, width, height);

    URL.revokeObjectURL(objectUrl);

    canvas.toBlob(
      (blob) => resolve(blob ?? file),
      'image/webp',
      quality
    );
  };

  img.onerror = () => {
    URL.revokeObjectURL(objectUrl);
    resolve(file); // fallback to original
  };

  img.src = objectUrl;
});

const resizeImage = (file, maxWidth, maxHeight) => new Promise((resolve, reject) => {
  const image = new Image();
  image.src = URL.createObjectURL(file);
  image.onload = () => {
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');

    let width = image.width;
    let height = image.height;

    if (width > height) {
      if (width > maxWidth) {
        height *= maxWidth / width;
        width = maxWidth;
      }
    } else {
      if (height > maxHeight) {
        width *= maxHeight / height;
        height = maxHeight;
      }
    }

    canvas.width = width;
    canvas.height = height;

    ctx.drawImage(image, 0, 0, width, height);

    canvas.toBlob((blob) => {
      resolve(blob);
    }, 'image/jpeg');
  };
  image.onerror = error => reject(error);
});

const uploadToS3 = async (signedUrl, file) => {
  try {
    const response = await fetch(signedUrl, {
      method: 'PUT',
      headers: { 'Content-Type': file.type || 'image/webp' },
      body: file
    });
    if (!response.ok) {
      // S3 returns XML error body on failure — log it for debugging
      const text = await response.text().catch(() => '');
      console.error(`S3 upload failed: HTTP ${response.status}`, text);
      throw new Error(`S3 rejected upload: HTTP ${response.status}`);
    }
    return signedUrl.split('?')[0];
  } catch (error) {
    console.error('Error uploading file to S3:', error);
    throw error;
  }
};

const uploadFile = async (file, filename) => {
  try {
    const preSignedUrl = await getPreSignedUrl(file, filename);
    const uploadedUrl = await uploadToS3(preSignedUrl.url, file);
    return uploadedUrl;
  } catch (error) {
    console.error('Error uploading file:', error);
    throw error;
  }
};

const IMAGE_VARIANT_WIDTHS = [200, 480, 800, 1600];

// Uploads <baseKey>.webp plus resized <baseKey>-w<width>.webp variants
const uploadImageWithVariants = async (file, baseKey) => {
  const original = await convertToWebP(file);
  await uploadFile(original, `${baseKey}.webp`);
  for (const w of IMAGE_VARIANT_WIDTHS) {
    const variant = await convertToWebP(file, w);
    await uploadFile(variant, `${baseKey}-w${w}.webp`);
  }
};

const uploadAllImages = async (title) => {
  if (!selectedFiles.value.length) return;
  uploadStatus.value = `Uploading 0 / ${selectedFiles.value.length}...`;
  for (let i = 0; i < selectedFiles.value.length; i++) {
    const { file } = selectedFiles.value[i];
    await uploadImageWithVariants(file, `${title}_${i + 1}`);
    uploadStatus.value = `Uploading ${i + 1} / ${selectedFiles.value.length}...`;
  }
  uploadStatus.value = `✓ ${selectedFiles.value.length} image(s) uploaded.`;
};

// ---- Edit modal image helpers ----

const removeEditExistingImage = async (key) => {
  try {
    await $fetch(`${config.public.apiBase}/image/images/${encodeURIComponent(key)}`, {
      method: 'DELETE',
      headers: { Authorization: `Bearer ${token}` }
    });
    editImages.value = editImages.value.filter(k => k !== key);
    editImagesOriginal.value = editImagesOriginal.value.filter(k => k !== key);
  } catch (e) {
    console.error('Failed to delete image', e);
    editImageStatus.value = '✗ Failed to delete image.';
  }
};

const moveEditExistingUp = (index) => {
  if (index === 0) return;
  const arr = editImages.value;
  [arr[index - 1], arr[index]] = [arr[index], arr[index - 1]];
};

const moveEditExistingDown = (index) => {
  const arr = editImages.value;
  if (index === arr.length - 1) return;
  [arr[index], arr[index + 1]] = [arr[index + 1], arr[index]];
};

const reorderEditImages = async () => {
  try {
    editImageStatus.value = 'Reordering images...';
    const result = await $fetch(`${config.public.apiBase}/image/images/reorder`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ keys: editImages.value })
    });
    editImages.value = result.keys;
    editImagesOriginal.value = [...result.keys];
  } catch (e) {
    console.error('Failed to reorder images', e);
    editImageStatus.value = '✗ Failed to reorder images.';
    throw e;
  }
};

let editFileIdCounter = 0;

const onEditFilesSelected = (event) => {
  const files = Array.from(event.target.files);
  for (const file of files) {
    editNewFiles.value.push({ id: ++editFileIdCounter, file, preview: URL.createObjectURL(file) });
  }
  event.target.value = '';
};

const moveEditUp = (index) => {
  if (index === 0) return;
  const arr = editNewFiles.value;
  [arr[index - 1], arr[index]] = [arr[index], arr[index - 1]];
};

const moveEditDown = (index) => {
  const arr = editNewFiles.value;
  if (index === arr.length - 1) return;
  [arr[index], arr[index + 1]] = [arr[index + 1], arr[index]];
};

const removeEditNewFile = (index) => {
  URL.revokeObjectURL(editNewFiles.value[index].preview);
  editNewFiles.value.splice(index, 1);
};

const uploadEditImages = async (title) => {
  if (!editNewFiles.value.length) return;
  const startIndex = editImages.value.length + 1;
  editImageStatus.value = `Uploading 0 / ${editNewFiles.value.length}...`;
  for (let i = 0; i < editNewFiles.value.length; i++) {
    const { file } = editNewFiles.value[i];
    await uploadImageWithVariants(file, `${title}_${startIndex + i}`);
    editImageStatus.value = `Uploading ${i + 1} / ${editNewFiles.value.length}...`;
  }
  editImageStatus.value = `✓ ${editNewFiles.value.length} image(s) uploaded.`;
};

let token = '';

const handleAuthError = (error) => {
  const status = error?.response?.status ?? error?.status;
  if (status === 401 || status === 403) {
    console.error('[manager] auth error, redirecting to login:', error?.request || '', status, error?.data);
    if (process.client) localStorage.removeItem('access_token');
    navigateTo('/login?session=expired');
    return true;
  }
  return false;
};

const getFlavours = async () => {
  try {
    const data = await $fetch(`${config.public.apiBase}/product/flavours/`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    flavours.value = data.flavours;
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error fetching flavours:', error);
  }
};

const getTypes = async () => {
  try {
    const data = await $fetch(`${config.public.apiBase}/product/types/`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    types.value = data.types;
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error fetching types:', error);
  }
};

const addType = async () => {
  const name = newType.value.trim();
  if (!name) return;
  try {
    const data = await $fetch(`${config.public.apiBase}/product/types/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ name })
    });
    types.value = data.types;
    newType.value = '';
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error adding type:', error);
  }
};

const addFlavour = async () => {
  const name = newFlavour.value.trim();
  if (!name) return;
  try {
    const data = await $fetch(`${config.public.apiBase}/product/flavours/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
      body: JSON.stringify({ name })
    });
    flavours.value = data.flavours;
    newFlavour.value = '';
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error adding flavour:', error);
  }
};

const getProducts = async () => {
  try {
    const data = await $fetch(`${config.public.apiBase}/product/products`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    products.value = data;
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error fetching products:', error);
  }
};

const createProduct = async () => {
  try {
    await $fetch(`${config.public.apiBase}/product/create_product/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        ...product.value,
        bundle_items: serializeBundleItems(product.value)
      })
    });
    await uploadAllImages(product.value.title);
    selectedFiles.value.forEach(f => URL.revokeObjectURL(f.preview));
    selectedFiles.value = [];
    product.value = {
      product_type: '',
      title: '',
      description: '',
      instructions: '',
      characteristics: defaultCharacteristics(),
      price: null,
      flavour: '',
      weight: null,
      bundle_items: []
    };
    createBundleSelect.value = '';
    createBundleQty.value = 1;
    newPurpose.value = '';
    newSkinType.value = '';
    await getProducts();
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error creating product:', error);
  }
};

const deleteProduct = async (productId) => {
  try {
    await $fetch(`${config.public.apiBase}/product/products/${productId}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });
    await getProducts();
    await getBanners(); // banners of a deleted product are removed by the backend
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error deleting product:', error);
  }
};

// ---- Banners ----
const apiBase = useApiBase();
const banners = ref([]);
const bannerStatus = ref('');
const bannerForm = ref(null); // { id, product_id, custom_title, custom_subtitle, is_active, custom_image_key, newFile, newPreview, removeImage }
const bannerFormStatus = ref('');
const bannerSaving = ref(false);
const bannerProductQuery = ref('');
const deletingBanner = ref(null);

const authHeaders = () => ({ Authorization: `Bearer ${token}` });

const getBanners = async () => {
  try {
    banners.value = await $fetch(`${apiBase}/banners/admin`, { headers: authHeaders() });
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error fetching banners:', error);
  }
};

const bannerProductOptions = computed(() => {
  const q = bannerProductQuery.value.trim().toLowerCase();
  return products.value.filter(p => !q || p.title.toLowerCase().includes(q));
});

const selectedBannerProduct = computed(() =>
  products.value.find(p => p.id === bannerForm.value?.product_id) || null
);

// Preview of what the banner will use: new file > existing custom image > nothing
const bannerPreviewUrl = computed(() => {
  const f = bannerForm.value;
  if (!f) return '';
  if (f.newPreview) return f.newPreview;
  if (f.custom_image_key && !f.removeImage) return f.currentImageUrl || '';
  return '';
});

const startBannerCreate = () => {
  bannerProductQuery.value = '';
  bannerFormStatus.value = '';
  bannerForm.value = {
    id: null, product_id: '', custom_title: '', custom_subtitle: '', is_active: true,
    custom_image_key: null, currentImageUrl: '', newFile: null, newPreview: '', removeImage: false
  };
};

const startBannerEdit = (b) => {
  bannerProductQuery.value = '';
  bannerFormStatus.value = '';
  bannerForm.value = {
    id: b.id,
    product_id: b.product_id,
    custom_title: b.custom_title || '',
    custom_subtitle: b.custom_subtitle || '',
    is_active: b.is_active,
    custom_image_key: b.custom_image_key,
    currentImageUrl: b.is_custom_image ? imageWithWidth(b.image_url, 800) : '',
    newFile: null, newPreview: '', removeImage: false
  };
};

const cancelBannerForm = () => {
  if (bannerForm.value?.newPreview) URL.revokeObjectURL(bannerForm.value.newPreview);
  bannerForm.value = null;
  bannerFormStatus.value = '';
};

const onBannerFileSelected = (event) => {
  const file = event.target.files?.[0];
  event.target.value = '';
  if (!file) return;
  if (bannerForm.value.newPreview) URL.revokeObjectURL(bannerForm.value.newPreview);
  bannerForm.value.newFile = file;
  bannerForm.value.newPreview = URL.createObjectURL(file);
  bannerForm.value.removeImage = false;
};

const removeBannerImage = () => {
  const f = bannerForm.value;
  if (f.newPreview) URL.revokeObjectURL(f.newPreview);
  f.newFile = null;
  f.newPreview = '';
  f.removeImage = true; // saved as custom_image_key = null (backend cleans up S3)
};

// Uploads banners/<uuid>.webp plus -w<width> variants straight to S3; returns the key
const uploadBannerImage = async (file) => {
  const { key, urls } = await $fetch(`${apiBase}/banners/upload-url`, {
    method: 'POST',
    headers: authHeaders()
  });
  await uploadToS3(urls.original, await convertToWebP(file, 1600));
  for (const w of IMAGE_VARIANT_WIDTHS) {
    await uploadToS3(urls[String(w)], await convertToWebP(file, w));
  }
  return key;
};

const saveBanner = async () => {
  const f = bannerForm.value;
  if (!f?.product_id) return;
  bannerSaving.value = true;
  try {
    let newKey = null;
    if (f.newFile) {
      bannerFormStatus.value = 'Завантаження зображення…';
      newKey = await uploadBannerImage(f.newFile);
    }
    const body = {
      product_id: f.product_id,
      custom_title: f.custom_title.trim() || null,
      custom_subtitle: f.custom_subtitle.trim() || null,
      is_active: f.is_active
    };
    if (newKey) body.custom_image_key = newKey;
    else if (f.removeImage) body.custom_image_key = null;

    bannerFormStatus.value = 'Збереження…';
    await $fetch(f.id ? `${apiBase}/banners/${f.id}` : `${apiBase}/banners/`, {
      method: f.id ? 'PATCH' : 'POST',
      headers: { 'Content-Type': 'application/json', ...authHeaders() },
      body: JSON.stringify(body)
    });
    cancelBannerForm();
    bannerStatus.value = '✓ Банер збережено.';
    await getBanners();
  } catch (error) {
    if (!handleAuthError(error)) {
      console.error('Error saving banner:', error);
      bannerFormStatus.value = '✗ Не вдалося зберегти банер.';
    }
  } finally {
    bannerSaving.value = false;
  }
};

const toggleBanner = async (b) => {
  try {
    await $fetch(`${apiBase}/banners/${b.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json', ...authHeaders() },
      body: JSON.stringify({ is_active: !b.is_active })
    });
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error toggling banner:', error);
  }
  await getBanners();
};

const moveBanner = async (index, delta) => {
  const target = index + delta;
  if (target < 0 || target >= banners.value.length) return;
  const ids = banners.value.map(b => b.id);
  [ids[index], ids[target]] = [ids[target], ids[index]];
  try {
    await $fetch(`${apiBase}/banners/reorder`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json', ...authHeaders() },
      body: JSON.stringify({ banner_ids: ids })
    });
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error reordering banners:', error);
  }
  await getBanners();
};

const deleteBannerConfirmed = async () => {
  const id = deletingBanner.value.id;
  deletingBanner.value = null;
  try {
    await $fetch(`${apiBase}/banners/${id}`, { method: 'DELETE', headers: authHeaders() });
  } catch (error) {
    if (!handleAuthError(error)) console.error('Error deleting banner:', error);
  }
  await getBanners();
};

onMounted(() => {
  token = localStorage.getItem('access_token') ?? '';
  checkAdminAccess();
  getFlavours();
  getTypes();
  getProducts();
  getBanners();
});
</script>

<style scoped>
.manager-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px 16px 40px;
}

.page-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 28px;
  padding-bottom: 16px;
  border-bottom: 2px solid #eee;
}

.page-title {
  font-size: 1.6rem;
  color: #333;
  margin: 0;
}

.back-link {
  color: #753BBD;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.95rem;
  white-space: nowrap;
}

.back-link:hover {
  text-decoration: underline;
}

/* Grid layout */
.manager-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
  align-items: start;
}

@media (max-width: 768px) {
  .manager-grid {
    grid-template-columns: 1fr;
  }
}

/* Cards */
.card {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.08);
  padding: 24px;
}

.card-title {
  font-size: 1.2rem;
  color: #444;
  margin: 0 0 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #eee;
}

/* Form */
.product-form {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

label {
  font-weight: 600;
  font-size: 0.9rem;
  color: #555;
}

input,
textarea,
select {
  width: 100%;
  padding: 9px 11px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 0.95rem;
  transition: border-color 0.2s;
  box-sizing: border-box;
}

input:focus,
textarea:focus,
select:focus {
  outline: none;
  border-color: #753BBD;
}

textarea {
  min-height: 80px;
  resize: vertical;
}

/* Buttons */
.btn-primary {
  padding: 10px 20px;
  background: #753BBD;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
  align-self: flex-start;
}

.btn-primary:hover { background: #984ABD; }

.btn-secondary {
  padding: 10px 20px;
  background: #eee;
  color: #333;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  cursor: pointer;
}

.btn-secondary:hover { background: #ddd; }

.btn-danger {
  padding: 10px 20px;
  background: #c00;
  color: #fff;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-danger:hover { background: #a00; }

.btn-edit {
  padding: 6px 12px;
  background: #f0ebfa;
  color: #753BBD;
  border: 1px solid #c9b0e8;
  border-radius: 5px;
  font-size: 0.85rem;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-edit:hover { background: #e2d5f5; }

.btn-delete {
  padding: 6px 12px;
  background: #fdecea;
  color: #c00;
  border: 1px solid #f5c6c3;
  border-radius: 5px;
  font-size: 0.85rem;
  cursor: pointer;
  transition: background 0.2s;
}

.btn-delete:hover { background: #fbd8d5; }

/* Product List */
.product-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.product-list-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px;
  border: 1px solid #eee;
  border-radius: 7px;
  background: #fafafa;
}

.product-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
  min-width: 0;
}

.product-name {
  font-weight: 600;
  font-size: 0.95rem;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.product-price {
  font-size: 0.85rem;
  color: #753BBD;
  font-weight: 500;
}

.product-actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.empty-list {
  text-align: center;
  color: #aaa;
  font-style: italic;
  padding: 20px 0;
}

/* Add option row */
.add-option-row {
  display: flex;
  gap: 8px;
  margin-top: 5px;
}

.add-option-row input {
  flex: 1;
}

.add-option-row button {
  padding: 8px 12px;
  background: #753BBD;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.85rem;
  white-space: nowrap;
}

.add-option-row button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

/* Image Upload */
.image-upload-section {
  gap: 8px;
}

.image-preview-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.image-preview-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 6px;
  background: #fafafa;
}

.order-badge {
  font-weight: bold;
  font-size: 1rem;
  min-width: 22px;
  text-align: center;
  color: #753BBD;
}

.preview-thumb {
  width: 52px;
  height: 52px;
  object-fit: cover;
  border-radius: 4px;
  border: 1px solid #ccc;
}

.file-name {
  flex: 1;
  font-size: 0.82rem;
  color: #555;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.reorder-buttons {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.reorder-buttons button {
  width: 28px;
  height: 22px;
  padding: 0;
  font-size: 0.75rem;
  cursor: pointer;
  border: 1px solid #ccc;
  border-radius: 3px;
  background: #fff;
}

.reorder-buttons button:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.remove-btn {
  background: none;
  border: none;
  color: #c00;
  font-size: 1rem;
  cursor: pointer;
  padding: 0 4px;
}

.upload-status {
  font-size: 0.9rem;
  color: #369b74;
  font-weight: bold;
}

/* Modals */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 16px;
}

.modal {
  background: #fff;
  border-radius: 10px;
  padding: 28px 32px;
  width: 100%;
  max-width: 560px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 8px 32px rgba(0,0,0,0.2);
}

.modal-sm {
  max-width: 420px;
}

.modal h2 {
  margin: 0 0 20px;
  font-size: 1.3rem;
  color: #333;
}

.modal p {
  color: #555;
  margin-bottom: 8px;
}

.modal-actions {
  display: flex;
  gap: 12px;
  margin-top: 20px;
  flex-wrap: wrap;
}

.characteristics-editor {
  border: 1px solid #eee;
  padding: 12px;
  border-radius: 8px;
  background: #fafafa;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.section-label {
  font-size: 0.95rem;
  color: #753BBD;
  margin-bottom: 4px;
}

.chips-container {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 4px;
}

.chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #f0ebfa;
  color: #753BBD;
  border: 1px solid #c9b0e8;
  padding: 4px 10px;
  border-radius: 16px;
  font-size: 0.85rem;
}

.chip button {
  background: none;
  border: none;
  color: #753BBD;
  cursor: pointer;
  padding: 0;
  font-size: 0.8rem;
  line-height: 1;
}

.bundle-editor {
  border: 1px solid #eee;
  padding: 12px;
  border-radius: 8px;
  background: #fafafa;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.bundle-editor .add-option-row select {
  flex: 1;
}

.bundle-editor .add-option-row .bundle-qty-input {
  flex: 0 0 70px;
  width: 70px;
}

.bundle-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.bundle-row {
  display: flex;
  align-items: center;
  gap: 8px;
  background: #f0ebfa;
  border: 1px solid #c9b0e8;
  border-radius: 8px;
  padding: 6px 10px;
}

.bundle-row-title {
  flex: 1;
  color: #753BBD;
  font-size: 0.9rem;
}

.bundle-qty {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.bundle-qty input {
  width: 56px;
}

.bundle-qty button,
.bundle-remove {
  background: #753BBD;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  padding: 4px 9px;
  font-size: 0.85rem;
}

.bundle-remove {
  background: none;
  color: #753BBD;
}

/* Banners */
.banners-card {
  margin-top: 24px;
}

.banner-admin-list {
  list-style: none;
  padding: 0;
  margin: 16px 0 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.banner-admin-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border: 1px solid #eee;
  border-radius: 7px;
  background: #fafafa;
  flex-wrap: wrap;
}

.banner-admin-item.inactive {
  opacity: 0.6;
}

.banner-admin-thumb {
  width: 140px;
  height: 64px;
  flex-shrink: 0;
  border-radius: 6px;
  overflow: hidden;
  background: #eee;
  display: flex;
  align-items: center;
  justify-content: center;
}

.banner-admin-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.banner-no-image {
  font-size: 0.75rem;
  color: #aaa;
  text-align: center;
}

.banner-admin-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  flex: 1;
  min-width: 160px;
}

.banner-kind {
  font-size: 0.75rem;
  font-weight: 600;
  color: #753BBD;
  text-transform: uppercase;
}

.banner-subtitle-preview {
  font-size: 0.8rem;
  color: #777;
}

.banner-toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 500;
  cursor: pointer;
}

.banner-toggle input {
  width: auto;
}

.banner-hint {
  margin: 0;
  font-size: 0.8rem;
  color: #888;
}

.banner-form-preview img {
  max-width: 100%;
  max-height: 160px;
  border-radius: 6px;
  border: 1px solid #ddd;
}

.banner-product-picker {
  list-style: none;
  margin: 0;
  padding: 0;
  max-height: 180px;
  overflow-y: auto;
  border: 1px solid #ddd;
  border-radius: 6px;
}

.banner-product-picker li {
  display: flex;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 11px;
  cursor: pointer;
  font-size: 0.9rem;
}

.banner-product-picker li:hover {
  background: #f0ebfa;
}

.banner-product-picker li.selected {
  background: #e2d5f5;
  font-weight: 600;
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

</style>