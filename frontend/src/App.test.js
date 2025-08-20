import { render, screen } from '@testing-library/react';
import App from './App';

test('renders Code Companion header', () => {
  render(<App />);
  const headerElement = screen.getByText(/Code Companion/i);
  expect(headerElement).toBeInTheDocument();
});

test('renders Connect with GitHub button when not authenticated', () => {
  // Assume not authenticated
  render(<App />);
  const button = screen.getByText(/Connect with GitHub/i);
  expect(button).toBeInTheDocument();
});