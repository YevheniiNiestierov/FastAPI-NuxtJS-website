<template>
  <section
    v-if="banners && banners.length"
    ref="rootEl"
    class="banner-carousel"
    aria-roledescription="carousel"
    aria-label="Банери"
    @mouseenter="hovered = true"
    @mouseleave="hovered = false"
    @focusin="focused = true"
    @focusout="onFocusOut"
  >
    <div
      class="banner-viewport"
      @touchstart.passive="onTouchStart"
      @touchmove.passive="onTouchMove"
      @touchend="onTouchEnd"
      @touchcancel="resetTouch"
    >
      <div class="banner-track" :style="trackStyle">
        <div
          v-for="(banner, i) in banners"
          :key="banner.id"
          class="banner-slide"
          role="group"
          aria-roledescription="slide"
          :aria-label="`${i + 1} з ${banners.length}`"
          :aria-hidden="i === current ? 'false' : 'true'"
        >
          <NuxtLink
            :to="`/products/${banner.product_slug || banner.product_id}`"
            class="banner-link"
            :class="banner.is_custom_image ? 'banner-link--custom' : 'banner-link--product'"
            :tabindex="i === current ? 0 : -1"
            :aria-label="banner.display_title"
            @click.capture="onLinkClick"
          >
            <div class="banner-media">
              <img
                :src="banner.image_url"
                :srcset="srcsetFor(banner)"
                :sizes="banner.is_custom_image ? '(max-width: 1200px) 100vw, 1200px' : '(max-width: 768px) 100vw, 600px'"
                :alt="banner.display_title"
                :loading="i === 0 ? 'eager' : 'lazy'"
                :fetchpriority="i === 0 ? 'high' : 'auto'"
                decoding="async"
                draggable="false"
                class="banner-image"
              >
            </div>
            <div class="banner-text">
              <span v-if="banner.product_type" class="banner-type">{{ banner.product_type }}</span>
              <span class="banner-title">{{ banner.display_title }}</span>
              <span class="banner-price">{{ banner.product_price }} ₴</span>
              <span v-if="banner.custom_subtitle" class="banner-subtitle">{{ banner.custom_subtitle }}</span>
            </div>
          </NuxtLink>
        </div>
      </div>
    </div>

    <template v-if="banners.length > 1">
      <button type="button" class="banner-arrow banner-arrow--prev" aria-label="Попередній банер" @click="prev">‹</button>
      <button type="button" class="banner-arrow banner-arrow--next" aria-label="Наступний банер" @click="next">›</button>

      <div class="banner-dots">
        <button
          v-for="(banner, i) in banners"
          :key="banner.id"
          type="button"
          class="banner-dot"
          :class="{ active: i === current }"
          :aria-label="`Банер ${i + 1}`"
          :aria-current="i === current ? 'true' : undefined"
          @click="goTo(i)"
        ></button>
      </div>
    </template>
  </section>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue';
import { imageSrcset } from '~/utils/image';

const props = defineProps({
  banners: { type: Array, default: () => [] }
});

const AUTOPLAY_MS = 5000;
const SWIPE_THRESHOLD = 50;

const current = ref(0);
const hovered = ref(false);
const focused = ref(false);
const reducedMotion = ref(false);
const mounted = ref(false);
const dragOffset = ref(0);
const dragging = ref(false);
const rootEl = ref(null);

const count = computed(() => props.banners.length);
const trackStyle = computed(() => ({
  transform: `translate3d(calc(${-current.value * 100}% + ${dragOffset.value}px), 0, 0)`,
  transition: dragging.value ? 'none' : undefined
}));

const srcsetFor = (banner) =>
  imageSrcset(banner.image_url, banner.is_custom_image ? [480, 800, 1600] : [480, 800]);

const goTo = (index) => {
  if (!count.value) return;
  current.value = (index + count.value) % count.value;
};
const next = () => goTo(current.value + 1);
const prev = () => goTo(current.value - 1);

watch(count, (n) => {
  if (current.value >= n) current.value = 0;
});

// ---- autoplay (client only) ----
let timer = null;
const stopTimer = () => {
  if (timer !== null) {
    clearInterval(timer);
    timer = null;
  }
};
const startTimer = () => {
  stopTimer();
  if (!mounted.value || reducedMotion.value || count.value < 2) return;
  if (hovered.value || focused.value) return;
  timer = setInterval(next, AUTOPLAY_MS);
};

watch([hovered, focused, count], startTimer);
// restart the countdown after any manual change
watch(current, startTimer);

const onFocusOut = (event) => {
  if (!rootEl.value || !rootEl.value.contains(event.relatedTarget)) focused.value = false;
};

let motionQuery = null;
const onMotionChange = (e) => {
  reducedMotion.value = e.matches;
  startTimer();
};

onMounted(() => {
  mounted.value = true;
  motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  reducedMotion.value = motionQuery.matches;
  motionQuery.addEventListener?.('change', onMotionChange);
  startTimer();
});

onBeforeUnmount(() => {
  stopTimer();
  motionQuery?.removeEventListener?.('change', onMotionChange);
});

// ---- touch swipe ----
let startX = 0;
let startY = 0;
let horizontal = false;
let swiped = false;

const resetTouch = () => {
  dragging.value = false;
  horizontal = false;
  dragOffset.value = 0;
};

const onTouchStart = (e) => {
  if (count.value < 2 || e.touches.length !== 1) return;
  startX = e.touches[0].clientX;
  startY = e.touches[0].clientY;
  dragging.value = true;
  horizontal = false;
  swiped = false;
};

const onTouchMove = (e) => {
  if (!dragging.value) return;
  const dx = e.touches[0].clientX - startX;
  const dy = e.touches[0].clientY - startY;
  if (!horizontal) {
    if (Math.abs(dx) > 10 && Math.abs(dx) > Math.abs(dy)) horizontal = true;
    else return; // vertical gesture: let the page scroll
  }
  dragOffset.value = dx;
};

const onTouchEnd = (e) => {
  if (!dragging.value) return;
  const dx = (e.changedTouches[0]?.clientX ?? startX) - startX;
  const wasHorizontal = horizontal;
  resetTouch();
  if (wasHorizontal && Math.abs(dx) >= SWIPE_THRESHOLD) {
    swiped = true;
    dx < 0 ? next() : prev();
  } else if (wasHorizontal) {
    swiped = true; // short drag: snap back without following the link
  }
};

// a swipe must not open the product page
const onLinkClick = (e) => {
  if (swiped) {
    e.preventDefault();
    e.stopPropagation();
    swiped = false;
  }
};
</script>

<style scoped>
.banner-carousel {
  position: relative;
  max-width: 1200px;
  margin: 0 auto 32px;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  background: #f0ebfa;
}

.banner-viewport {
  overflow: hidden;
  touch-action: pan-y;
}

.banner-track {
  display: flex;
  transition: transform 0.5s ease;
  will-change: transform;
}

.banner-slide {
  flex: 0 0 100%;
  min-width: 0;
}

.banner-link {
  position: relative;
  display: block;
  width: 100%;
  aspect-ratio: 8 / 3;
  color: inherit;
  text-decoration: none;
  overflow: hidden;
}

/* ---- custom (wide) banner graphic: image fills the slide, text on a gradient ---- */
.banner-link--custom .banner-media {
  position: absolute;
  inset: 0;
}

.banner-link--custom .banner-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.banner-link--custom::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(90deg, rgba(15, 23, 42, 0.65) 0%, rgba(15, 23, 42, 0.25) 55%, rgba(15, 23, 42, 0) 100%);
  pointer-events: none;
}

.banner-link--custom .banner-text {
  position: absolute;
  inset: 0 auto 0 0;
  z-index: 1;
  max-width: 60%;
  padding: 0 64px;
  justify-content: center;
  color: #fff;
}

/* ---- product photo (square / portrait): split layout, photo framed on the right ---- */
.banner-link--product {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  gap: 24px;
  padding: 20px 64px;
  background: linear-gradient(135deg, #f0ebfa 0%, #e2d5f5 100%);
  box-sizing: border-box;
}

.banner-link--product .banner-media {
  grid-column: 2;
  grid-row: 1;
  height: 100%;
  aspect-ratio: 1 / 1;
  border-radius: 14px;
  overflow: hidden;
  box-shadow: 0 6px 16px rgba(117, 59, 189, 0.25);
  background: #fff;
}

.banner-link--product .banner-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.banner-link--product .banner-text {
  grid-column: 1;
  grid-row: 1;
  color: #1e293b;
}

/* ---- text ---- */
.banner-text {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.banner-title {
  font-size: clamp(1.3rem, 3vw, 2.2rem);
  font-weight: 800;
  line-height: 1.2;
  overflow-wrap: anywhere;
}

.banner-subtitle {
  font-size: clamp(0.9rem, 1.6vw, 1.1rem);
  line-height: 1.4;
  opacity: 0.9;
}

.banner-type {
  font-size: clamp(0.75rem, 1.2vw, 0.9rem);
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  opacity: 0.85;
}

.banner-link--product .banner-type {
  color: #753BBD;
}

/* price: same size as the title, directly below it */
.banner-price {
  margin-top: -6px;
  font-size: clamp(1.3rem, 3vw, 2.2rem);
  font-weight: 800;
  line-height: 1.2;
}

.banner-link--product .banner-price {
  color: #753BBD;
}

/* ---- controls ---- */
.banner-arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 2;
  width: 40px;
  height: 40px;
  padding: 0;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.9);
  color: #753BBD;
  font-size: 1.6rem;
  line-height: 1;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
  transition: background 0.2s;
}

.banner-arrow:hover { background: #fff; }
.banner-arrow--prev { left: 12px; }
.banner-arrow--next { right: 12px; }

.banner-dots {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 12px;
  z-index: 2;
  display: flex;
  justify-content: center;
  gap: 8px;
}

.banner-dot {
  width: 10px;
  height: 10px;
  padding: 0;
  border: 2px solid #753BBD;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.9);
  cursor: pointer;
  transition: background 0.2s, transform 0.2s;
}

.banner-dot.active {
  background: #753BBD;
  transform: scale(1.2);
}

.banner-arrow:focus-visible,
.banner-dot:focus-visible,
.banner-link:focus-visible {
  outline: 3px solid #984ABD;
  outline-offset: -3px;
}

/* ---- responsive ---- */
@media (max-width: 768px) {
  .banner-carousel {
    border-radius: 12px;
    margin-bottom: 24px;
  }

  .banner-link {
    aspect-ratio: 4 / 3;
  }

  .banner-link--custom .banner-text {
    inset: auto 0 0 0;
    max-width: none;
    padding: 0 20px 36px;
    justify-content: flex-end;
  }

  .banner-link--custom::after {
    background: linear-gradient(0deg, rgba(15, 23, 42, 0.75) 0%, rgba(15, 23, 42, 0) 70%);
  }

  .banner-link--product {
    grid-template-columns: 1fr;
    grid-template-rows: 1fr auto;
    gap: 12px;
    padding: 16px 16px 36px;
  }

  .banner-link--product .banner-media {
    grid-column: 1;
    grid-row: 1;
    justify-self: center;
    height: 100%;
    min-height: 0;
  }

  .banner-link--product .banner-text {
    grid-column: 1;
    grid-row: 2;
    align-items: center;
    text-align: center;
  }

  .banner-link--product .banner-price {
    align-self: center;
  }

  .banner-arrow {
    width: 32px;
    height: 32px;
    font-size: 1.3rem;
  }

  .banner-arrow--prev { left: 6px; }
  .banner-arrow--next { right: 6px; }
}

@media (prefers-reduced-motion: reduce) {
  .banner-track,
  .banner-dot,
  .banner-arrow {
    transition: none;
  }
}
</style>

