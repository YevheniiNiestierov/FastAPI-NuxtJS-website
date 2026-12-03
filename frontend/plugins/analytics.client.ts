// Client-only: loads gtag.js (no GTM) and reports SPA page views.
// No-ops when NUXT_PUBLIC_GA_ID and NUXT_PUBLIC_GADS_ID are both empty;
// never runs on admin/auth pages (/manager, /login).
export default defineNuxtPlugin((nuxtApp) => {
  const analytics = useAnalytics();
  const router = useRouter();

  // Attribution (UTM / gclid) is first-party and independent of the tracking scripts.
  analytics.captureAttribution();

  if (!analytics.enabled) return;

  const sendPageView = (path: string) => {
    if (isExcludedPath(path)) return;
    // Wait a tick so the page <title> has been updated by useHead
    setTimeout(() => analytics.pageView(path, document.title), 0);
  };

  // Initial landing page: counted once, after the app has mounted.
  nuxtApp.hook('app:mounted', () => {
    const path = router.currentRoute.value.path;
    if (isExcludedPath(path)) return;
    analytics.init();
    sendPageView(path);
  });

  // Subsequent SPA navigations only (the first navigation is the initial load).
  router.afterEach((to, from) => {
    if (nuxtApp.isHydrating) return;
    if (to.path === from.path) return; // query/hash-only changes
    if (isExcludedPath(to.path)) return;
    analytics.captureAttribution();
    analytics.init();
    sendPageView(to.path);
  });
});

