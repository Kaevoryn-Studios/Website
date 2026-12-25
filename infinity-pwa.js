(function () {
  "use strict";
  const installButton = document.createElement("button");
  installButton.type = "button";
  installButton.className = "secondary";
  installButton.id = "installMyInfinity";
  installButton.textContent = "✧ INSTALL MY INFINITY";
  installButton.setAttribute("aria-label", "Install My Infinity on this device");

  const profileRow = document.querySelector(".infinity-app .profile-row");
  const status = document.createElement("p");
  status.className = "status-line";
  status.id = "appInstallStatus";
  status.setAttribute("role", "status");
  status.setAttribute("aria-live", "polite");
  if (profileRow) {
    profileRow.appendChild(installButton);
    profileRow.parentNode.appendChild(status);
  }

  let installPrompt = null;
  const isStandalone = window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;

  function showStatus(message) {
    if (status) status.textContent = message;
  }

  if (isStandalone) {
    installButton.textContent = "✓ MY INFINITY IS INSTALLED";
    installButton.disabled = true;
    showStatus("You're using the installed My Infinity app.");
  } else {
    showStatus("Install My Infinity for an app-style home-screen experience.");
  }

  window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault();
    installPrompt = event;
    installButton.hidden = false;
  });

  installButton.addEventListener("click", async () => {
    if (isStandalone) return;
    if (installPrompt) {
      installPrompt.prompt();
      const choice = await installPrompt.userChoice;
      if (choice && choice.outcome === "accepted") {
        showStatus("My Infinity is being added to your device.");
      } else {
        showStatus("Installation was not completed. You can try again anytime.");
      }
      installPrompt = null;
      return;
    }
    showStatus(/iPhone|iPad|iPod/.test(navigator.userAgent)
      ? "On iPhone or iPad: open Share in Safari, then choose Add to Home Screen."
      : "If your browser supports installation, open its menu and choose Install app or Add to Home screen. Use Chrome for the full install prompt.");
  });

  window.addEventListener("appinstalled", () => {
    installPrompt = null;
    installButton.textContent = "✓ MY INFINITY IS INSTALLED";
    installButton.disabled = true;
    showStatus("My Infinity has been installed on this device.");
  });

  if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) {
    window.addEventListener("load", () => {
      navigator.serviceWorker.register("./service-worker.js", { scope: "./" })
        .then(() => showStatus(isStandalone
          ? "Installed app ready. Core app files are available for offline launch."
          : "App setup ready. Install My Infinity to add it to your home screen."))
        .catch(() => showStatus("Install controls are available, but offline setup could not be registered in this browser."));
    });
  } else {
    showStatus("This browser does not support the offline app service.");
  }
})();
