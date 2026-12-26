(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const fold = window.PersonalFrontendFold;
  const transition = window.PersonalFrontendTransition;
  const lifetime = new AbortController();
  const on = (node, type, handler, capture = false) =>
    node.addEventListener(type, handler, {capture, signal: lifetime.signal});
  const urls = new Set();
  const messages = [
    {speaker: "阿喵", text: "这期的封面，你想画什么？", files: []},
    {speaker: "我", text: "一只戴着耳机的黑猫，坐在屋顶听夜风。", files: []},
    {speaker: "阿喵", text: "好啊！有喜欢的参考图吗？发来一起看看。", files: []}
  ];
  const pending = [];
  let undo = null;
  let importing = false;
  let generation = 0;
  let view = "chat";

  // CARD_HOVER uses the bundled tick. One activation path covers mouse, keyboard and touch.
  const tick = new Audio("../blog-button-tick.wav");
  let soundEnabled = true;
  let lastHover = -Infinity;
  function playTick(event) {
    const button = event.target.closest("button");
    if (!soundEnabled || document.hidden || !button || button.disabled ||
        button.closest("[hidden],[inert],[aria-disabled=true]") || !button.getClientRects().length) return;
    if (event.type === "pointerover") {
      if (event.pointerType !== "mouse" || button.contains(event.relatedTarget) ||
          !navigator.userActivation?.hasBeenActive || performance.now() - lastHover < 90) return;
      lastHover = performance.now();
    } else if (button === $("sound")) return;
    tick.currentTime = 0;
    tick.play().catch(() => {});
  }
  on(document, "pointerover", playTick);
  on(document, "click", playTick, true);
  on($("sound"), "click", () => {
    soundEnabled = !soundEnabled;
    $("sound").setAttribute("aria-pressed", String(soundEnabled));
    if (!soundEnabled) tick.pause();
  });
  on(document, "visibilitychange", () => { if (document.hidden) tick.pause(); });

  function status(text) { $("status").textContent = text; }
  function node(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text) el.textContent = text;
    return el;
  }
  function release(file) {
    if (urls.delete(file.url)) URL.revokeObjectURL(file.url);
  }
  function finishUndo(discard = true) {
    if (!undo) return;
    clearTimeout(undo.timer);
    if (discard) release(undo.file);
    undo = null;
    $("undo").hidden = true;
  }
  function remove(file, list) {
    const index = list.indexOf(file);
    if (index < 0) return;
    finishUndo();
    list.splice(index, 1);
    const message = messages.find(item => item.files === list);
    const position = messages.indexOf(message);
    if (message && !message.text && !list.length) messages.splice(position, 1);
    undo = {list, file, index, message, position, timer: setTimeout(() => {
      const focused = document.activeElement === $("undo");
      finishUndo();
      if ($("status").textContent === "已删除图片，8 秒内可撤销。") status("");
      if (focused) $("title").focus();
    }, 8000)};
    $("undo").hidden = false;
    status("已删除图片，8 秒内可撤销。");
    render();
    $("undo").focus();
  }
  on($("undo"), "click", () => {
    if (!undo) return;
    const {list, file, index, message, position} = undo;
    if (message && !messages.includes(message)) messages.splice(position, 0, message);
    list.splice(index, 0, file);
    finishUndo(false);
    status("已恢复图片。");
    render();
    $("title").focus();
  });
  let previewTrigger = null;
  let confirmTrigger = null;
  function picture(file, list) {
    const box = node("div", "pic");
    const thumb = node("button", "thumb");
    const del = node("button", "icon", "×");
    thumb.type = del.type = "button";
    const img = node("img");
    img.src = file.url;
    img.alt = file.name;
    thumb.setAttribute("aria-label", "预览 " + file.name);
    del.setAttribute("aria-label", "删除 " + file.name);
    thumb.append(img);
    thumb.addEventListener("click", () => {
      previewTrigger = thumb;
      $("large").src = file.url;
      $("name").textContent = file.name;
      $("preview").showModal();
    });
    del.addEventListener("click", () => remove(file, list));
    box.append(thumb, del);
    return box;
  }
  on($("close"), "click", () => $("preview").close());
  on($("preview"), "close", () => {
    $("large").removeAttribute("src");
    const target = previewTrigger?.isConnected ? previewTrigger : $("title");
    previewTrigger = null;
    target.focus();
  });

  function row(item, index) {
    const me = item.speaker === "我";
    const line = node("article", me ? "message me" : "message");
    const avatar = node("span", "avatar", me ? "✦" : "喵");
    avatar.setAttribute("aria-hidden", "true");
    const body = node("div", "bubble");
    body.dataset.pfFold = me ? "bubble-right" : "bubble-left";
    body.dataset.pfFoldVariant = index % 3;
    body.append(node("b", "", item.speaker));
    if (item.text) body.append(node("p", "", item.text));
    if (item.files.length) {
      const images = node("div", "images");
      for (const file of item.files) images.append(picture(file, item.files));
      body.append(images);
    }
    line.append(avatar, body);
    return line;
  }

  function sync() {
    $("send").disabled = importing || (!pending.length && !$("text").value.trim());
    $("add").disabled = importing;
    $("add").setAttribute("aria-busy", String(importing));
    $("clear").disabled = !(messages.length || pending.length || undo || importing || $("text").value);
  }
  function render() {
    const log = $("messages");
    const top = log.scrollTop;
    log.querySelectorAll("[data-pf-fold]").forEach(fold.unmount);
    log.replaceChildren(...messages.map(row));
    if (!messages.length) log.append(node("p", "", "对话已清空。写下第一条灵感吧。"));
    $("pending").replaceChildren(...pending.map(file => picture(file, pending)));
    $("photos").replaceChildren(...messages.flatMap(m => m.files.map(file => picture(file, m.files))));
    $("empty").hidden = Boolean($("photos").childElementCount);
    fold.mount(log);
    log.scrollTop = top;
    sync();
  }
  on($("text"), "input", sync);
  on($("draft"), "submit", event => {
    event.preventDefault();
    const text = $("text").value.trim();
    if (importing || (!text && !pending.length)) return;
    if (undo?.list === pending) finishUndo();
    messages.push({speaker: "我", text, files: pending.splice(0)});
    $("text").value = "";
    render();
    $("messages").scrollTop = $("messages").scrollHeight;
    $("text").focus();
    status("已添加到本地对话。");
  });

  async function addFiles(files) {
    if (importing || !files.length) return;
    const token = generation;
    importing = true;
    sync();
    status("正在读取图片…");
    let added = 0;
    try {
      for (const file of files) {
        if (pending.length >= 6) break;
        if (!/^image\/(png|jpeg|webp|gif)$/.test(file.type) || file.size > 10 * 1024 * 1024) continue;
        const record = {name: file.name, url: URL.createObjectURL(file)};
        urls.add(record.url);
        const test = new Image();
        test.src = record.url;
        try { await test.decode(); }
        catch {
          release(record);
          if (token !== generation) return;
          continue;
        }
        if (token !== generation) return;
        pending.push(record);
        added++;
      }
      status(added === files.length ? "已添加 " + added + " 张待发图片。" :
        "部分图片未添加。最多 6 张，每张限 10 MB，支持有效的 PNG、JPEG、WebP 或 GIF。");
    } catch {
      status("无法读取图片，请重新选择。");
    } finally {
      if (token === generation) {
        importing = false;
        $("pending").replaceChildren(...pending.map(file => picture(file, pending)));
        sync();
      }
    }
  }
  on($("add"), "click", () => $("files").click());
  on($("files"), "change", () => {
    const files = Array.from($("files").files);
    $("files").value = "";
    addFiles(files);
  });
  on(document, "dragover", e => {
    e.preventDefault();
    $("draft").classList.toggle("drag", $("draft").contains(e.target));
  });
  on($("draft"), "dragleave", () => $("draft").classList.remove("drag"));
  on(document, "drop", e => {
    e.preventDefault();
    $("draft").classList.remove("drag");
    const dropped = e.dataTransfer?.files;
    if (dropped?.length && $("draft").contains(e.target) && !$("draft").closest("[inert]")) addFiles(Array.from(dropped));
  });

  function reset() {
    generation++;
    importing = false;
    finishUndo();
    for (const url of urls) URL.revokeObjectURL(url);
    urls.clear();
    pending.length = messages.length = 0;
    $("text").value = "";
  }
  on($("clear"), "click", () => {
    confirmTrigger = $("clear");
    $("confirm").showModal();
  });
  on($("cancel"), "click", () => $("confirm").close());
  on($("confirm"), "close", () => {
    const target = confirmTrigger?.isConnected && !confirmTrigger.disabled ? confirmTrigger : $("title");
    confirmTrigger = null;
    target.focus();
  });
  on($("erase"), "click", () => {
    confirmTrigger = null;
    $("confirm").close();
    reset();
    render();
    status("已清空对话及图片。");
    $("title").focus();
  });

  const scenes = document.querySelectorAll("[data-scene]");
  for (const button of scenes) on(button, "click", () => {
    document.documentElement.dataset.pfScene = button.dataset.scene;
    for (const option of scenes) option.setAttribute("aria-pressed", String(option === button));
  });
  const tabs = document.querySelectorAll("[data-view]");
  function show(next) {
    view = next;
    for (const tab of tabs) {
      if (tab.dataset.view === view) tab.setAttribute("aria-current", "page");
      else tab.removeAttribute("aria-current");
    }
    $("chat").hidden = view !== "chat";
    $("gallery").hidden = view !== "gallery";
    // Preserve the SVG child managed by the geometry controller.
    $("title").lastChild.textContent = view === "chat" ? "封面编辑室" : "图片库";
    fold.refresh();
  }
  const destination = () => location.hash === "#view-gallery" ? "gallery" : "chat";
  async function navigate() {
    if (transition.isRunning()) return;
    while (destination() !== view && !lifetime.signal.aborted) {
      await transition.play(() => show(destination()));
      transition.focus($("title"));
    }
  }
  for (const tab of tabs) on(tab, "click", () => {
    if (!transition.isRunning() && view !== tab.dataset.view) location.hash = "view-" + tab.dataset.view;
  });
  on(window, "hashchange", navigate);
  on(window, "pagehide", event => {
    tick.pause();
    fold.destroy();
    if (!event.persisted) {
      lifetime.abort();
      reset();
      tick.removeAttribute("src");
      tick.load();
    }
  });
  on(window, "pageshow", event => { if (event.persisted) fold.mount(); });
  render();
  show(destination());
  fold.mount();
})();
