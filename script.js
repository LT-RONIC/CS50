const display = document.getElementById('display');
const buttons = document.querySelectorAll('.button');
let currentValue = '';
let resetNext = false;

function updateDisplay(value) {
  display.textContent = value || '0';
}

function sanitizeExpression(expression) {
  return expression.replace(/[^0-9.+\-*/()%]/g, '');
}

function calculate(expression) {
  const sanitized = sanitizeExpression(expression);
  try {
    const result = Function(`"use strict"; return (${sanitized})`)();
    if (Number.isFinite(result)) {
      return String(result);
    }
  } catch (error) {
    // If invalid math, fall through to error
  }
  return 'Error';
}

function handleInput(value, action) {
  if (action === 'clear') {
    currentValue = '';
    resetNext = false;
    updateDisplay(currentValue);
    return;
  }

  if (action === 'delete') {
    if (resetNext) {
      currentValue = '';
      resetNext = false;
    } else {
      currentValue = currentValue.slice(0, -1);
    }
    updateDisplay(currentValue);
    return;
  }

  if (action === 'percent') {
    if (currentValue) {
      const value = calculate(`(${currentValue})/100`);
      currentValue = value === 'Error' ? '' : value;
      updateDisplay(currentValue);
      resetNext = true;
    }
    return;
  }

  if (action === 'equals') {
    if (!currentValue) return;
    const value = calculate(currentValue);
    currentValue = value === 'Error' ? '' : value;
    updateDisplay(value);
    resetNext = true;
    return;
  }

  if (resetNext && /[0-9.]/.test(value)) {
    currentValue = '';
    resetNext = false;
  }

  if (value === '.' && currentValue.slice(-1) === '.') return;

  if (/[+\-*/]/.test(value) && currentValue === '') {
    return;
  }

  currentValue += value;
  updateDisplay(currentValue);
}

buttons.forEach(button => {
  button.addEventListener('click', () => {
    const value = button.dataset.value;
    const action = button.dataset.action;
    handleInput(value, action);
  });
});

window.addEventListener('keydown', event => {
  const { key } = event;

  if (key === 'Enter' || key === '=') {
    event.preventDefault();
    handleInput(undefined, 'equals');
    return;
  }

  if (key === 'Backspace') {
    handleInput(undefined, 'delete');
    return;
  }

  if (key === 'Escape') {
    handleInput(undefined, 'clear');
    return;
  }

  if (key === '%') {
    handleInput(undefined, 'percent');
    return;
  }

  const allowed = '0123456789.+-*/';
  if (allowed.includes(key)) {
    handleInput(key, undefined);
  }
});
