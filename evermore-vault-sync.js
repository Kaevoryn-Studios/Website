/* EVERMORE Connected Memory Vault — explicit cloud refresh controls.
   Private records remain in Supabase; this script never stores or caches record data locally. */
(function () {
  'use strict';
  const button = document.getElementById('sync-vault');
  const status = document.getElementById('vault-sync-status');
  if (!button || !status) return;

  const announce = (message, state) => {
    status.textContent = message;
    status.dataset.state = state;
  };
  const refreshAvailability = () => {
    const online = navigator.onLine;
    button.disabled = !online;
    if (!online) announce('Offline — reconnect to refresh your private cloud records.', 'offline');
  };

  window.addEventListener('evermore-vault-sync', event => {
    const detail = event.detail || {};
    if (detail.state === 'syncing') {
      button.disabled = true;
      announce('Checking your private cloud records…', 'syncing');
    } else if (detail.state === 'synced') {
      const when = detail.at ? new Date(detail.at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) : 'just now';
      announce('Cloud records refreshed · ' + when, 'synced');
      button.disabled = !navigator.onLine;
    } else if (detail.state === 'error') {
      announce('Refresh failed. Your saved cloud records were not changed. Please try again.', 'error');
      button.disabled = !navigator.onLine;
    }
  });

  button.addEventListener('click', async () => {
    if (!navigator.onLine) {
      announce('Offline — reconnect before refreshing.', 'offline');
      return;
    }
    if (typeof window.evermoreVaultSyncNow !== 'function') {
      announce('Sign in to refresh your private cloud records.', 'info');
      return;
    }
    button.disabled = true;
    try {
      await window.evermoreVaultSyncNow();
    } catch (_) {
      announce('Refresh failed. Your saved cloud records were not changed. Please try again.', 'error');
      button.disabled = !navigator.onLine;
    }
  });

  window.addEventListener('online', () => {
    button.disabled = false;
    announce('Connection restored. Select SYNC NOW to refresh.', 'info');
  });
  window.addEventListener('offline', refreshAvailability);

  const initial = window.evermoreVaultSyncState;
  if (initial && initial.state === 'synced') {
    const when = initial.at ? new Date(initial.at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) : 'just now';
    announce('Cloud records refreshed · ' + when, 'synced');
  } else if (initial && initial.state === 'error') {
    announce('Refresh failed. Your saved cloud records were not changed. Please try again.', 'error');
  } else if (initial && initial.state === 'syncing') {
    button.disabled = true;
    announce('Checking your private cloud records…', 'syncing');
  } else {
    announce(navigator.onLine ? 'Sign in to load your private cloud records.' : 'Offline — reconnect to refresh your private cloud records.', navigator.onLine ? 'info' : 'offline');
  }
  if (!initial || initial.state !== 'syncing') refreshAvailability();
})();
