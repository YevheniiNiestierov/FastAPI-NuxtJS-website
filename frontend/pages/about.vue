<template>
  <div class="about-wrapper">
    <header class="about-header">
      <NuxtLink to="/" class="back-link">← Повернутись до магазину</NuxtLink>
    </header>

    <main class="about-content">
      <section class="brand-section">
        <img
          src="/natur_savon_logo_250.webp"
          srcset="/natur_savon_logo_250.webp 250w, /natur_savon_logo_360.webp 360w, /natur_savon_logo_500.webp 500w"
          sizes="250px"
          alt="Natur Savon Logo"
          width="250"
          height="250"
          decoding="async"
          class="brand-image"
        />
      </section>

      <section class="about-card">
        <h1 class="about-title">Про нас</h1>
        <p>
          <strong>Natur Savon</strong> — це сімейна майстерня, яку ми заснували у <strong>2023 році</strong>. Усе почалося з простого бажання робити справжнє мило без зайвої хімії — таке, яким приємно користуватися щодня самим і хочеться ділитися з близькими.
        </p>

        <p>
          Ми не працюємо з готовою мильною основою і не додаємо синтетичних ПАРів. Кожну партію варимо з нуля <strong>вручну холодним способом</strong> із натуральних олій. Це займає більше часу, ніж фабричне виробництво, але саме так мило зберігає м’якість і не пересушує шкіру.
        </p>

        <p>
          Навіть <strong>пакування ми робимо самі</strong> — вручну й без зайвого пластику. Для нас важливо, щоб із першого дотику до пакунка й до останнього шматочка відчувалася жива робота, а не конвеєр.
        </p>
      </section>

      <section class="values-section">
        <div class="value-card">
          <span class="value-icon">🌿</span>
          <h3>Натуральність</h3>
          <p>Тільки природні інгредієнти без парабенів та SLS</p>
        </div>
        <div class="value-card">
          <span class="value-icon">🤲</span>
          <h3>Ручна робота</h3>
          <p>Кожен виріб виготовлений вручну з особливою увагою</p>
        </div>
        <div class="value-card">
          <span class="value-icon">♻️</span>
          <h3>Екологічність</h3>
          <p>Екологічне пакування та відповідальне виробництво</p>
        </div>
      </section>

      <section class="about-card">
        <h2 class="about-subtitle">Наші контакти</h2>
        <p class="about-text">📧 Email: <a href="mailto:natursavon@gmail.com" class="contact-link">natursavon@gmail.com</a></p>
        <p class="about-text">📱 Instagram: <a href="https://instagram.com/natur_savon" target="_blank" class="contact-link">@natur_savon</a></p>
      </section>

      <div class="legal-link-section">
        <NuxtLink to="/contract" class="legal-link">📄 Публічний договір</NuxtLink>
      </div>
    </main>
  </div>
</template>

<script setup>
usePageSeo({
  title: 'Про нас — Natur Savon',
  description: 'Natur Savon — виробник натурального мила та косметики ручної роботи в Україні. Дізнайтеся про наш підхід, склад та цінності.'
});
</script>

<style scoped>
.about-wrapper {
  font-family: 'Inter', -apple-system, sans-serif;
  background-color: transparent;
  min-height: 100vh;
  padding: 40px 20px;
  color: #1e293b;
}

.about-header {
  max-width: 860px;
  margin: 0 auto 32px;
}

.back-link {
  color: #753BBD;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.95rem;
}

.back-link:hover {
  text-decoration: underline;
}

.about-content {
  max-width: 860px;
  margin: 0 auto;
}

.brand-section {
  max-width: 860px;
  margin: 0 auto 40px;
  text-align: center;
  background: white;
  padding: 40px;
  border-radius: 16px;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.brand-image {
  max-width: 300px;
  height: auto;
  object-fit: contain;
}

@media (max-width: 768px) {
  .brand-image {
    max-width: 200px;
  }
  .brand-section {
    padding: 20px;
  }
}

.about-card {
  background: white;
  border-radius: 16px;
  padding: 36px 40px;
  box-shadow: 0 4px 6px -1px rgba(0,0,0,0.08);
  margin-bottom: 28px;
}

.about-title {
  font-size: 2rem;
  font-weight: 800;
  margin: 0 0 20px;
  color: #753BBD;
}

.about-subtitle {
  font-size: 1.4rem;
  font-weight: 700;
  margin: 0 0 16px;
  color: #753BBD;
}

.about-text {
  font-size: 1rem;
  line-height: 1.75;
  color: #475569;
  margin-bottom: 14px;
}

.values-section {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 20px;
  margin-bottom: 28px;
}

.value-card {
  background: white;
  border-radius: 16px;
  padding: 28px 24px;
  text-align: center;
  box-shadow: 0 4px 6px -1px rgba(0,0,0,0.08);
}

.value-icon {
  font-size: 2.4rem;
  display: block;
  margin-bottom: 12px;
}

.value-card h3 {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0 0 8px;
  color: #1e293b;
}

.value-card p {
  font-size: 0.9rem;
  color: #64748b;
  margin: 0;
}

.contact-link {
  color: #753BBD;
  text-decoration: none;
  font-weight: 600;
}

.contact-link:hover {
  text-decoration: underline;
}

.legal-link-section {
  text-align: center;
  margin-top: 8px;
}

.legal-link {
  color: #753BBD;
  font-weight: 600;
  text-decoration: none;
  font-size: 1rem;
}

.legal-link:hover {
  text-decoration: underline;
}
</style>

