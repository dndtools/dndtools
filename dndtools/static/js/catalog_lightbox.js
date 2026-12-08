(() => {
  const LABEL_CLOSE = {
    'pt-BR': 'Fechar ilustração',
    pt: 'Fechar ilustração',
    en: 'Close illustration',
  };

  let dialog;
  let image;
  let closeButton;
  let lastFocus = null;

  function closeLabel() {
    const lang = (document.documentElement.lang || 'en').trim();
    return LABEL_CLOSE[lang] || LABEL_CLOSE[lang.split('-')[0]] || LABEL_CLOSE.en;
  }

  function ensureDialog() {
    if (dialog) return dialog;

    dialog = document.createElement('dialog');
    dialog.className = 'catalog-lightbox';
    dialog.setAttribute('aria-modal', 'true');

    const figure = document.createElement('figure');
    figure.className = 'catalog-lightbox-figure';

    image = document.createElement('img');
    image.className = 'catalog-lightbox-image';
    image.alt = '';

    closeButton = document.createElement('button');
    closeButton.type = 'button';
    closeButton.className = 'catalog-lightbox-close';
    closeButton.setAttribute('aria-label', closeLabel());
    closeButton.textContent = '×';

    figure.appendChild(image);
    dialog.appendChild(closeButton);
    dialog.appendChild(figure);
    document.body.appendChild(dialog);

    closeButton.addEventListener('click', close);
    dialog.addEventListener('click', (event) => {
      if (event.target === dialog) close();
    });
    dialog.addEventListener('cancel', (event) => {
      event.preventDefault();
      close();
    });
    dialog.addEventListener('close', () => {
      image.removeAttribute('src');
      image.alt = '';
      if (lastFocus && typeof lastFocus.focus === 'function') {
        lastFocus.focus();
      }
      lastFocus = null;
    });

    return dialog;
  }

  function open(url, altText, trigger) {
    if (!url) return;
    ensureDialog();
    lastFocus = trigger || document.activeElement;
    image.src = url;
    image.alt = altText || '';
    closeButton.setAttribute('aria-label', closeLabel());
    if (typeof dialog.showModal === 'function') {
      dialog.showModal();
    } else {
      dialog.setAttribute('open', '');
    }
    closeButton.focus();
  }

  function close() {
    if (!dialog) return;
    if (typeof dialog.close === 'function' && dialog.open) {
      dialog.close();
      return;
    }
    dialog.removeAttribute('open');
    dialog.dispatchEvent(new Event('close'));
  }

  document.addEventListener('click', (event) => {
    const trigger = event.target.closest('[data-catalog-lightbox]');
    if (!trigger) return;
    const url = trigger.getAttribute('data-catalog-lightbox');
    if (!url) return;
    event.preventDefault();
    const nestedImage = trigger.querySelector('img');
    open(url, nestedImage ? nestedImage.alt : '', trigger);
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && dialog && (dialog.open || dialog.hasAttribute('open'))) {
      close();
    }
  });
})();
