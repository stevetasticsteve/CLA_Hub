/*
 * Lightweight vanilla JS tags input compatible with django-taggit
 * and Bootstrap 5 (replaces jQuery bootstrap-tagsinput v0.8.0).
 */
(function () {
  "use strict";

  function parseTags(str) {
    var tags = [];
    if (!str) {
      return tags;
    }
    var current = "";
    var inQuotes = false;
    for (var i = 0; i < str.length; i++) {
      var ch = str[i];
      if (ch === '"') {
        inQuotes = !inQuotes;
      } else if (ch === "," && !inQuotes) {
        var trimmed = current.trim();
        if (trimmed) {
          tags.push(trimmed);
        }
        current = "";
      } else {
        current += ch;
      }
    }
    var last = current.trim();
    if (last) {
      tags.push(last);
    }
    return tags;
  }

  function formatTags(tags) {
    return tags
      .map(function (tag) {
        var clean = tag.replace(/"/g, "");
        return /[\s,]/.test(clean) ? '"' + clean + '"' : clean;
      })
      .join(", ");
  }

  function initTagsInput(element) {
    if (element.dataset.tagsinputInitialized) {
      return;
    }
    element.dataset.tagsinputInitialized = "true";
    element.classList.add("visually-hidden");

    var items = [];
    var container = document.createElement("div");
    container.className = "bootstrap-tagsinput";

    var input = document.createElement("input");
    input.type = "text";
    input.placeholder = element.getAttribute("placeholder") || "";
    container.appendChild(input);

    element.parentNode.insertBefore(container, element);

    function syncValue() {
      element.value = formatTags(items);
      element.dispatchEvent(new Event("change", { bubbles: true }));
    }

    function createTagElement(text) {
      var tag = document.createElement("span");
      tag.className = "badge text-bg-info";
      tag.appendChild(document.createTextNode(text));

      var removeBtn = document.createElement("span");
      removeBtn.setAttribute("data-role", "remove");
      removeBtn.setAttribute("role", "button");
      removeBtn.setAttribute("aria-label", "Remove " + text);
      removeBtn.addEventListener("click", function () {
        removeTag(text, tag);
      });

      tag.appendChild(removeBtn);
      return tag;
    }

    function addSingleTag(text) {
      if (!text || items.indexOf(text) !== -1) {
        return false;
      }
      items.push(text);
      container.insertBefore(createTagElement(text), input);
      return true;
    }

    function addTag(raw, skipSync) {
      var changed = false;
      parseTags(raw).forEach(function (text) {
        if (addSingleTag(text)) {
          changed = true;
        }
      });
      if (changed && !skipSync) {
        syncValue();
      }
    }

    function removeTag(text, tagEl) {
      var idx = items.indexOf(text);
      if (idx !== -1) {
        items.splice(idx, 1);
      }
      if (tagEl && tagEl.parentNode === container) {
        container.removeChild(tagEl);
      }
      syncValue();
    }

    function flushInput() {
      if (input.value.trim()) {
        addTag(input.value);
        input.value = "";
      }
    }

    // Load initial tags without re-parsing or rewriting the value unnecessarily
    parseTags(element.value).forEach(addSingleTag);

    container.addEventListener("click", function () {
      input.focus();
    });

    container.addEventListener("focusin", function () {
      container.classList.add("focus");
    });

    container.addEventListener("focusout", function () {
      container.classList.remove("focus");
    });

    input.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter" || ev.key === ",") {
        ev.preventDefault();
        flushInput();
      } else if (ev.key === "Backspace" && input.value === "" && items.length > 0) {
        var lastText = items[items.length - 1];
        var badges = container.querySelectorAll(".badge");
        removeTag(lastText, badges[badges.length - 1]);
      }
    });

    input.addEventListener("blur", function () {
      flushInput();
    });

    input.addEventListener("paste", function (ev) {
      var pasted = (ev.clipboardData || window.clipboardData).getData("text");
      if (pasted && pasted.indexOf(",") !== -1) {
        ev.preventDefault();
        addTag(input.value + pasted);
        input.value = "";
      }
    });

    var form = element.form;
    if (form) {
      form.addEventListener("submit", function () {
        flushInput();
      });
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    document
      .querySelectorAll('input[data-role="tagsinput"]')
      .forEach(initTagsInput);
  });
})();
