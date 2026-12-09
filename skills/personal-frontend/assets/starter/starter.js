(() => {
  "use strict";

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  const storage = {
    get(key) {
      try { return window.localStorage.getItem(key); } catch { return null; }
    },
    set(key, value) {
      try { window.localStorage.setItem(key, value); } catch { /* non-sensitive preference only */ }
    }
  };

  let soundEnabled = storage.get("pf-neon-sound") !== "off";
  let audioContext = null;
  let lastHoverAt = 0;
  const lastActivationAt = new WeakMap();

  function ensureAudio() {
    if (!audioContext) {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (!AudioContext) return null;
      audioContext = new AudioContext();
    }
    if (audioContext.state === "suspended") {
      audioContext.resume().catch(() => {});
    }
    return audioContext;
  }

  function tick(createContext = false) {
    if (!soundEnabled || document.hidden) return;
    if (!audioContext && !createContext) return;
    const context = ensureAudio();
    if (!context) return;
    try {
      const now = context.currentTime;
      const oscillator = context.createOscillator();
      const gain = context.createGain();
      oscillator.type = "sine";
      oscillator.frequency.setValueAtTime(1100, now);
      oscillator.frequency.exponentialRampToValueAtTime(500, now + 0.018);
      gain.gain.setValueAtTime(0.12, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.018);
      oscillator.connect(gain).connect(context.destination);
      oscillator.start(now);
      oscillator.stop(now + 0.023);
    } catch {
      /* audio is optional feedback */
    }
  }

  function controlFrom(target) {
    return target instanceof Element
      ? target.closest("button, .pf-button, .pf-icon-button, [role='button']")
      : null;
  }

  function cannotPlay(control) {
    return control.hasAttribute("data-no-sound")
      || control.matches(":disabled")
      || control.getAttribute("aria-disabled") === "true";
  }

  function activation(control, channel) {
    const now = Date.now();
    const previous = lastActivationAt.get(control) || 0;
    if (channel === "click" && now - previous < 1000) {
      lastActivationAt.delete(control);
      return;
    }
    lastActivationAt.set(control, now);
    tick(true);
  }

  document.addEventListener("pointerover", (event) => {
    if (event.pointerType !== "mouse") return;
    const control = controlFrom(event.target);
    if (!control || cannotPlay(control)) return;
    if (event.relatedTarget instanceof Node && control.contains(event.relatedTarget)) return;
    const now = Date.now();
    if (now - lastHoverAt < 90) return;
    lastHoverAt = now;
    tick(false);
  }, { passive: true });

  document.addEventListener("pointerdown", (event) => {
    if (event.button !== 0 || !event.isPrimary) return;
    const control = controlFrom(event.target);
    if (!control || cannotPlay(control)) return;
    activation(control, "pointer");
  }, { passive: true });

  document.addEventListener("keydown", (event) => {
    if (event.repeat || event.defaultPrevented) return;
    if (event.key !== "Enter" && event.key !== " ") return;
    const control = controlFrom(event.target);
    if (!control || cannotPlay(control)) return;
    if (event.key === " " && !control.matches("button, [role='button']")) return;
    activation(control, "keyboard");
  });

  document.addEventListener("click", (event) => {
    const control = controlFrom(event.target);
    if (!control) return;
    if (control.getAttribute("aria-disabled") === "true") {
      event.preventDefault();
      event.stopImmediatePropagation();
      return;
    }
    if (!cannotPlay(control)) activation(control, "click");
  }, true);

  const soundToggle = $("#sound-toggle");

  function renderSound() {
    soundToggle.setAttribute("aria-pressed", String(soundEnabled));
    soundToggle.setAttribute("aria-label", soundEnabled ? "关闭按钮声音" : "开启按钮声音");
  }

  soundToggle.addEventListener("click", () => {
    soundEnabled = !soundEnabled;
    storage.set("pf-neon-sound", soundEnabled ? "on" : "off");
    renderSound();
    if (soundEnabled) tick(true);
    showToast(soundEnabled ? "按钮声音已开启。" : "按钮声音已关闭。");
  });
  renderSound();

  const toasts = $("#toasts");

  function showToast(message) {
    const toast = document.createElement("div");
    toast.className = "pf-toast";
    toast.textContent = message;
    toasts.append(toast);
    requestAnimationFrame(() => toast.classList.add("is-visible"));
    window.setTimeout(() => {
      toast.classList.remove("is-visible");
      window.setTimeout(() => toast.remove(), 220);
    }, 3200);
  }

  const routeToggle = $("#route-demo-toggle");
  if (routeToggle) {
    const routeScreens = $$("[data-route-screen]");
    let activeRoute = "a";

    routeToggle.addEventListener("click", async () => {
      const transition = window.PersonalFrontendTransition;
      if (!transition) {
        showToast("切屏控制器未加载，视图保持不变。");
        return;
      }
      if (transition.isRunning()) return;

      routeToggle.disabled = true;
      routeToggle.setAttribute("aria-busy", "true");
      const idleLabel = routeToggle.textContent;
      routeToggle.textContent = "切换中…";
      try {
        const nextRoute = activeRoute === "a" ? "b" : "a";
        const played = await transition.play(() => {
          routeScreens.forEach((screen) => {
            screen.hidden = screen.dataset.routeScreen !== nextRoute;
          });
          activeRoute = nextRoute;
          routeToggle.textContent = nextRoute === "a" ? "切到借阅队列" : "切到馆藏索引";
        });
        if (played) {
          transition.focus(`[data-route-screen="${activeRoute}"] h4`);
        }
      } catch {
        showToast("切屏未完成，当前视图仍保持可用。");
      } finally {
        routeToggle.removeAttribute("aria-busy");
        routeToggle.disabled = false;
        if (routeToggle.textContent === "切换中…") {
          routeToggle.textContent = idleLabel;
        }
      }
    });
  }

  $$("[data-toast]").forEach((control) => {
    control.addEventListener("click", () => showToast(control.dataset.toast || "演示操作。"));
  });

  const navItems = $$(".pf-nav-item");
  navItems.forEach((item) => {
    item.addEventListener("click", () => {
      navItems.forEach((entry) => {
        entry.classList.remove("is-active");
        entry.removeAttribute("aria-current");
      });
      item.classList.add("is-active");
      item.setAttribute("aria-current", "page");
      closeSidebar();
    });
  });

  const sidebar = $("#sidebar");
  const scrim = $("#scrim");
  const menuToggle = $("#menu-toggle");
  const main = $(".pf-main");
  let menuTrigger = null;

  function openSidebar() {
    menuTrigger = document.activeElement instanceof HTMLElement ? document.activeElement : menuToggle;
    sidebar.classList.add("is-open");
    scrim.hidden = false;
    main.inert = true;
    document.body.classList.add("pf-nav-open");
    menuToggle.setAttribute("aria-expanded", "true");
    menuToggle.setAttribute("aria-label", "关闭导航");
    const first = sidebar.querySelector("a, button");
    if (first) first.focus();
  }

  function closeSidebar() {
    if (!sidebar.classList.contains("is-open")) return;
    sidebar.classList.remove("is-open");
    scrim.hidden = true;
    main.inert = false;
    document.body.classList.remove("pf-nav-open");
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "打开导航");
    if (menuTrigger instanceof HTMLElement) menuTrigger.focus();
    menuTrigger = null;
  }

  menuToggle.addEventListener("click", () => {
    if (sidebar.classList.contains("is-open")) closeSidebar();
    else openSidebar();
  });
  scrim.addEventListener("click", closeSidebar);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeSidebar();
  });

  const search = $("#run-search");
  const statusFilter = $("#status-filter");
  const rows = $$("#runs-body tr");
  const empty = $("#runs-empty");
  const count = $("#runs-count");

  function filterRuns() {
    const term = search.value.trim().toLowerCase();
    const state = statusFilter.value;
    let visible = 0;
    rows.forEach((row) => {
      const searchable = [...row.cells].slice(0, 4).map((cell) => cell.textContent).join(" ").toLowerCase();
      const matchesText = searchable.includes(term);
      const matchesState = state === "all" || row.dataset.status === state;
      const matches = matchesText && matchesState;
      row.hidden = !matches;
      if (matches) visible += 1;
    });
    empty.hidden = visible !== 0;
    count.textContent = `${visible} shown`;
  }

  search.addEventListener("input", filterRuns);
  statusFilter.addEventListener("change", filterRuns);

  const dialog = $("#run-dialog");
  const dialogForm = $("#dialog-form");
  const openButtons = [$("#open-dialog"), $("#open-dialog-secondary")];
  let dialogTrigger = null;

  function openDialog(trigger) {
    dialogTrigger = trigger;
    const name = $("#dialog-run-name");
    name.value = "";
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
    name.focus();
  }

  function closeDialog() {
    if (typeof dialog.close === "function") dialog.close();
    else dialog.removeAttribute("open");
  }

  openButtons.forEach((button) => button.addEventListener("click", () => openDialog(button)));
  $("#close-dialog").addEventListener("click", closeDialog);
  $("#cancel-dialog").addEventListener("click", closeDialog);
  dialog.addEventListener("click", (event) => {
    if (event.target === dialog) closeDialog();
  });
  dialog.addEventListener("close", () => {
    if (dialogTrigger instanceof HTMLElement) dialogTrigger.focus();
    dialogTrigger = null;
  });

  dialogForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const name = $("#dialog-run-name");
    if (!name.reportValidity()) return;
    closeDialog();
    showToast("演示提交：未写入服务端，也没有创建运行。");
  });

  $("#create-form").addEventListener("submit", (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    if (!form.reportValidity()) return;
    showToast("演示提交：表单未连接服务，未保存任何内容。");
  });

  $("#create-form").addEventListener("reset", () => {
    showToast("表单已重置，仅影响本地演示。");
  });
})();
