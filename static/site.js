const menu = document.querySelector('.menu');
menu.addEventListener('click', () => {
  const open = document.querySelector('nav').classList.toggle('open');
  menu.setAttribute('aria-expanded', String(open));
});

const dialog = document.querySelector('dialog');
const field = dialog.querySelector('input');
let pending;
document.addEventListener('submit', event => {
  const form = event.target;
  if (!form.dataset.confirm || pending === form) return;
  event.preventDefault();
  pending = form;
  dialog.querySelector('h2').textContent = form.dataset.confirm;
  field.value = '';
  field.required = form.hasAttribute('data-delete');
  field.parentElement.hidden = !field.required;
  dialog.returnValue = '';
  dialog.showModal();
});
dialog.querySelector('[type=button]').onclick = () => dialog.close();
dialog.onclose = () => {
  if (dialog.returnValue === 'yes') {
    if (field.required) pending.elements.confirmation.value = field.value;
    pending.requestSubmit();
  }
  pending = null;
};
