document.addEventListener('DOMContentLoaded', () => {
  const menuButton = document.querySelector('[data-menu-button]');
  const menu = document.querySelector('[data-menu]');
  menuButton?.addEventListener('click', () => menu?.classList.toggle('open'));

  document.querySelectorAll('[data-toggle-password]').forEach((button) => {
    button.addEventListener('click', () => {
      const input = button.parentElement.querySelector('input');
      const hidden = input.type === 'password';
      input.type = hidden ? 'text' : 'password';
      button.textContent = hidden ? 'Ocultar' : 'Mostrar';
    });
  });

  window.setTimeout(() => {
    document.querySelectorAll('.flash-stack .flash').forEach((item) => item.remove());
  }, 5000);
});
