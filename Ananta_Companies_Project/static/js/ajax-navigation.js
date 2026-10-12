
(function () {
    "use strict";

    let controller = null;

    document.addEventListener("click", async function (event) {
        const link = event.target.closest("a");

        if (
            !link ||
            link.hasAttribute("data-no-ajax") ||
            link.target === "_blank" ||
            link.hasAttribute("download") ||
            event.defaultPrevented ||
            event.button !== 0 ||
            event.ctrlKey ||
            event.metaKey ||
            event.shiftKey ||
            event.altKey
        ) {
            return;
        }

        const target = new URL(link.href, location.href);

        if (target.origin !== location.origin) return;
        if (!["http:", "https:"].includes(target.protocol)) return;

        if (
            target.pathname === location.pathname &&
            target.search === location.search
        ) {
            return;
        }

        const main = document.getElementById("page-content");
        if (!main) return;

        event.preventDefault();

        if (controller) controller.abort();
        controller = new AbortController();
        const thisController = controller;

        try {
            const response = await fetch(target.href, {
                credentials: "same-origin",
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                },
                signal: thisController.signal
            });

            if (!response.ok) throw new Error("HTTP " + response.status);

            const html = await response.text();
            const doc = new DOMParser().parseFromString(html, "text/html");
            const nextMain = doc.getElementById("page-content");

            if (!nextMain) {
                location.href = target.href;
                return;
            }

            const finalUrl = response.url || target.href;

            // All destination styles except explicitly shared styles.
            const destinationStyles = Array.from(
                doc.querySelectorAll('link[rel="stylesheet"][href]')
            ).filter(style => !style.hasAttribute("data-global-css"));

            const destinationUrls = new Set(
                destinationStyles.map(style =>
                    new URL(style.getAttribute("href"), finalUrl).href
                )
            );

            const currentPageStyles = Array.from(
                document.querySelectorAll(
                    'link[rel="stylesheet"][data-ajax-page-css]'
                )
            );

            const currentPageUrls = new Set(
                currentPageStyles.map(style =>
                    new URL(style.href, location.href).href
                )
            );

            // Load missing page CSS before showing the destination content.
            const toLoad = destinationStyles.filter(style =>
                !currentPageUrls.has(
                    new URL(style.getAttribute("href"), finalUrl).href
                )
            );

            await Promise.all(toLoad.map(style => new Promise((resolve, reject) => {
                const href = new URL(style.getAttribute("href"), finalUrl).href;

                const existing = Array.from(
                    document.querySelectorAll(
                        'link[rel="stylesheet"][href]'
                    )
                ).find(item => new URL(item.href, location.href).href === href);

                if (existing) {
                    resolve();
                    return;
                }

                const newStyle = document.createElement("link");
                newStyle.rel = "stylesheet";
                newStyle.href = href;
                newStyle.dataset.ajaxPageCss = "true";
                newStyle.onload = resolve;
                newStyle.onerror = () => {
                    newStyle.remove();
                    reject(new Error("CSS failed to load: " + href));
                };

                document.head.appendChild(newStyle);
            })));

            // Remove only the previous page's AJAX-managed CSS.
            currentPageStyles.forEach(style => {
                if (!destinationUrls.has(
                    new URL(style.href, location.href).href
                )) {
                    style.remove();
                }
            });

            // Preserve shared navbar, Bootstrap and global CSS.
            main.innerHTML = nextMain.innerHTML;
            document.title = doc.title;

            window.scrollTo(0, 0);

            document.dispatchEvent(new CustomEvent("ajax:page-loaded", {
                detail: { url: finalUrl }
            }));

        } catch (error) {
            if (error.name === "AbortError") return;

            console.error("AJAX navigation error:", error);
            location.href = target.href;

        } finally {
            if (controller && controller.signal === thisController.signal) {
                controller = null;
                main.removeAttribute("aria-busy");
            }
        }
    });
})();
