'use strict';

document.querySelectorAll('.resource').forEach(link => {
  link.addEventListener('click', event => {
    if (link.getAttribute('aria-disabled') === 'true') event.preventDefault();
  });
});

const copyButton = document.getElementById('copy-citation');
const copyStatus = document.getElementById('copy-status');
copyButton.addEventListener('click', async () => {
  const text = document.getElementById('bibtex').textContent.trim();
  let copied = false;
  if (navigator.clipboard && window.isSecureContext) {
    try { await navigator.clipboard.writeText(text); copied = true; } catch (_) {}
  }
  if (!copied) {
    const field = document.createElement('textarea');
    field.value = text;
    field.style.cssText = 'position:fixed;left:-9999px;top:0';
    document.body.appendChild(field);
    field.select();
    try { copied = document.execCommand('copy'); } catch (_) {}
    field.remove();
    copyButton.focus();
  }
  copyStatus.textContent = copied ? 'BibTeX copied to clipboard.' : 'Select the citation text below and copy it.';
  copyButton.textContent = copied ? 'Copied' : 'Copy BibTeX';
  window.setTimeout(() => { copyButton.textContent = 'Copy BibTeX'; }, 2200);
});

const dialog = document.getElementById('figure-dialog');
const image = document.getElementById('figure-image');
const caption = document.getElementById('figure-caption');
let figureTrigger = null;
if (typeof dialog.showModal === 'function') {
  document.querySelectorAll('.zoom-figure').forEach(link => {
    link.addEventListener('click', event => {
      event.preventDefault();
      figureTrigger = link;
      image.src = link.href;
      image.alt = link.querySelector('img').alt;
      caption.textContent = link.dataset.caption || image.alt;
      dialog.showModal();
      document.body.classList.add('modal-open');
    });
  });
  document.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    document.body.classList.remove('modal-open');
    if (figureTrigger) figureTrigger.focus();
  });
}
