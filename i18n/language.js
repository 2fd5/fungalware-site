(async function () {
  const preference = "fungalware-language";
  const defaultLanguage = "fungalware-region-language";

  function read(storage, key) {
    try { return window[storage].getItem(key); } catch { return null; }
  }

  function remember(storage, key, value) {
    try { window[storage].setItem(key, value); } catch { /* Links work without storage. */ }
  }

  for (const link of document.querySelectorAll(".language-switcher a[hreflang]")) {
    link.addEventListener("click", () => {
      remember("localStorage", preference, link.hreflang);
      link.hash = location.hash;
    });
  }

  // Visiting a localized URL directly shows that language.
  if (document.documentElement.lang !== "en") return;

  // The explicit English link also works when local storage is unavailable.
  const url = new URL(location.href);
  if (url.searchParams.get("lang") === "en") {
    remember("localStorage", preference, "en");
    if (read("localStorage", preference) === "en") {
      url.searchParams.delete("lang");
      history.replaceState(null, "", url);
    }
    return;
  }

  let language = read("localStorage", preference);
  if (!language) {
    language = read("sessionStorage", defaultLanguage);
    if (!language) {
      let country;
      try {
        const response = await fetch("/cdn-cgi/trace", {
          credentials: "omit",
          signal: AbortSignal.timeout(1800),
        });
        if (response.ok) country = (await response.text()).match(/^loc=([A-Z]{2})\r?$/m)?.[1];
      } catch { /* Use the browser setting if the country lookup fails. */ }
      const chineseBrowser = /^zh-(CN|Hans)(-|$)/i.test(navigator.language);
      language = country === "CN" || (!country && chineseBrowser) ? "zh-CN" : "en";
      remember("sessionStorage", defaultLanguage, language);
    }
  }

  // Honor a manual choice made while the country lookup was running.
  language = read("localStorage", preference) || language;
  if (language === "en") return;

  const alternate = Array.from(document.querySelectorAll('link[rel="alternate"][hreflang]'))
    .find(link => link.hreflang === language);
  if (alternate) location.replace(new URL(alternate.href).pathname + location.search + location.hash);
})();
