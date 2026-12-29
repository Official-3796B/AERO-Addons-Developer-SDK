"use strict";
(() => {
  const buttons = document.querySelectorAll(".codebox button");
  for (const button of buttons) {
    button.hidden = false;
    const label = button.textContent;
    let reset;
    button.addEventListener("click", async () => {
      const code = button.closest(".codebox").querySelector("code");
      const text = code.textContent;
      try {
        if (!navigator.clipboard) throw new Error("Clipboard unavailable");
        await navigator.clipboard.writeText(text);
      } catch (_) {
        const element = document.createElement("textarea");
        element.value = text;
        element.setAttribute("readonly", "");
        element.style.cssText = "position:fixed;left:-1000px;top:0";
        document.body.appendChild(element);
        element.select();
        let copied = false;
        try { copied = document.execCommand("copy"); } catch (_) {}
        element.remove();
        if (!copied) {
          const range = document.createRange();
          range.selectNodeContents(code);
          const selection = window.getSelection();
          selection.removeAllRanges();
          selection.addRange(range);
          button.textContent = "Selected";
          clearTimeout(reset);
          reset = setTimeout(() => { button.textContent = label; }, 1800);
          return;
        }
      }
      button.textContent = "Copied";
      clearTimeout(reset);
      reset = setTimeout(() => { button.textContent = label; }, 1800);
      button.focus();
    });
  }
})();
