import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';

test('unauthenticated visitor is redirected to the login page', async () => {
  localStorage.clear();
  render(<App />);
  expect(await screen.findByText(/welcome back/i)).toBeInTheDocument();
  expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument();
  expect(window.location.pathname).toBe('/login');
});
